"""
Extractor Masivo Seguro TMDb API v3 (8,807 títulos completos)
- Rate Limiter global: 16 req/s (margen ultra-seguro vs 40-50 req/s de TMDb)
- Reintento automático ante HTTP 429 (respetando Retry-After) y errores de red
- Caché incremental JSON con checkpoint cada 250 títulos (100% reanudable)
- Exporta: Fact_TMDB_Enriquecido.csv, Dim_Talento_TMDB.csv, flags en Fact_Titulos.csv y Streaming_Master_DB.xlsx
"""

import concurrent.futures
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import pandas as pd

BASE_DIR = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI"
ENV_PATH = os.path.join(BASE_DIR, ".env")
STAR_DIR = os.path.join(BASE_DIR, "data", "model_star")
CACHE_PATH = os.path.join(BASE_DIR, "data", "tmdb_cache.json")
EXCEL_PATH = os.path.join(BASE_DIR, "data", "Streaming_Master_DB.xlsx")


def load_env(path: str) -> dict:
    env = {}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip()
    return env


ENV = load_env(ENV_PATH)
API_KEY = ENV.get("TMDB_API_KEY", "")
API_BASE = ENV.get("TMDB_API_BASE_URL", "https://api.themoviedb.org/3")
IMG_BASE = ENV.get("TMDB_IMG_BASE_URL", "https://image.tmdb.org/t/p/w500")
IMG_ORIG = "https://image.tmdb.org/t/p/w780"


class RateLimiter:
    """Rate limiter thread-safe estricto (max_per_sec peticiones/segundo)."""
    def __init__(self, max_per_sec: float = 16.0):
        self.min_interval = 1.0 / max_per_sec
        self.lock = threading.Lock()
        self.next_time = time.monotonic()

    def wait(self):
        with self.lock:
            now = time.monotonic()
            if now < self.next_time:
                sleep_for = self.next_time - now
                self.next_time += self.min_interval
            else:
                sleep_for = 0.0
                self.next_time = now + self.min_interval
        if sleep_for > 0:
            time.sleep(sleep_for)


LIMITER = RateLimiter(max_per_sec=16.0)


def tmdb_get(endpoint: str, params: dict | None = None, retries: int = 3) -> dict | None:
    q = {"api_key": API_KEY, "language": "es-MX"}
    if params:
        q.update(params)
    url = f"{API_BASE}{endpoint}?{urllib.parse.urlencode(q)}"

    for attempt in range(retries):
        LIMITER.wait()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "JPV-Streaming-Analytics/2.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                retry_after = float(e.headers.get("Retry-After", 3))
                time.sleep(min(retry_after + 0.5, 10.0))
                continue
            if e.code == 404:
                return None
            time.sleep(1.0 * (attempt + 1))
        except Exception:
            time.sleep(1.0 * (attempt + 1))
    return None


def fetch_one(row: dict) -> tuple[str, dict | None, list[dict]]:
    show_id = row["show_id"]
    title = row["title"]
    is_movie = row["type"] == "Movie"
    year = int(row["release_year"]) if pd.notna(row["release_year"]) else None

    search_ep = "/search/movie" if is_movie else "/search/tv"
    params = {"query": title}
    if year:
        params["year" if is_movie else "first_air_date_year"] = year

    res = tmdb_get(search_ep, params)
    if not res or not res.get("results"):
        res = tmdb_get(search_ep, {"query": title})
    if not res or not res.get("results"):
        return show_id, None, []

    item = res["results"][0]
    tmdb_id = item.get("id")
    if not tmdb_id:
        return show_id, None, []

    detail_ep = f"/movie/{tmdb_id}" if is_movie else f"/tv/{tmdb_id}"
    det = tmdb_get(detail_ep, {"append_to_response": "credits"})
    if not det:
        return show_id, None, []

    poster = f"{IMG_BASE}{det['poster_path']}" if det.get("poster_path") else ""
    backdrop = f"{IMG_ORIG}{det['backdrop_path']}" if det.get("backdrop_path") else ""
    budget = int(det.get("budget") or 0) if is_movie else 0
    revenue = int(det.get("revenue") or 0) if is_movie else 0
    profit = revenue - budget if (budget > 0 and revenue > 0) else 0
    roi = round((revenue - budget) / budget, 4) if (budget > 0 and revenue > 0) else 0.0

    companies = [c.get("name", "") for c in det.get("production_companies", []) if c.get("name")]
    primary_company = companies[0] if companies else "Independiente / Netflix"

    enriched = {
        "show_id": show_id,
        "tmdb_id": int(tmdb_id),
        "title": title,
        "type": row["type"],
        "release_year": year or 0,
        "poster_url": poster,
        "backdrop_url": backdrop,
        "budget_usd": budget,
        "revenue_usd": revenue,
        "profit_usd": profit,
        "roi_ratio": roi,
        "tmdb_rating": round(float(det.get("vote_average") or 0.0), 2),
        "tmdb_votes": int(det.get("vote_count") or 0),
        "popularity": round(float(det.get("popularity") or 0.0), 2),
        "original_language": str(det.get("original_language") or "en").upper(),
        "production_company": primary_company,
        "tagline": str(det.get("tagline") or "").strip()[:180],
    }

    credits = det.get("credits", {})
    talent_rows = []
    for order, c in enumerate(credits.get("cast", [])[:5], start=1):
        prof = f"{IMG_BASE}{c['profile_path']}" if c.get("profile_path") else ""
        talent_rows.append({
            "show_id": show_id,
            "tmdb_id": int(tmdb_id),
            "title": title,
            "person_id": int(c.get("id") or 0),
            "person_name": str(c.get("name") or "").strip(),
            "role_type": "Actor / Elenco",
            "character_or_job": str(c.get("character") or "Reparto").strip()[:80],
            "profile_url": prof,
            "popularity": round(float(c.get("popularity") or 0.0), 2),
            "billing_order": order,
        })

    crew_added = 0
    for m in credits.get("crew", []):
        job = m.get("job", "")
        if job in {"Director", "Producer", "Executive Producer"} and crew_added < 3:
            prof = f"{IMG_BASE}{m['profile_path']}" if m.get("profile_path") else ""
            talent_rows.append({
                "show_id": show_id,
                "tmdb_id": int(tmdb_id),
                "title": title,
                "person_id": int(m.get("id") or 0),
                "person_name": str(m.get("name") or "").strip(),
                "role_type": "Director" if job == "Director" else "Productor",
                "character_or_job": job,
                "profile_url": prof,
                "popularity": round(float(m.get("popularity") or 0.0), 2),
                "billing_order": 10 + crew_added,
            })
            crew_added += 1

    return show_id, enriched, talent_rows


def load_or_seed_cache() -> dict:
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    cache = {}
    enr_csv = os.path.join(STAR_DIR, "Fact_TMDB_Enriquecido.csv")
    tal_csv = os.path.join(STAR_DIR, "Dim_Talento_TMDB.csv")
    if os.path.exists(enr_csv):
        df_e = pd.read_csv(enr_csv).fillna("")
        df_t = pd.read_csv(tal_csv).fillna("") if os.path.exists(tal_csv) else pd.DataFrame()
        t_by_show = {}
        if len(df_t):
            for sid, grp in df_t.groupby("show_id"):
                t_by_show[str(sid)] = grp.to_dict("records")
        for r in df_e.to_dict("records"):
            sid = str(r["show_id"])
            cache[sid] = {"enriched": r, "talent": t_by_show.get(sid, [])}
    return cache


def save_cache(cache: dict):
    tmp = CACHE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False)
    os.replace(tmp, CACHE_PATH)


def main():
    if not API_KEY:
        raise RuntimeError("Falta TMDB_API_KEY en .env")

    fact = pd.read_csv(os.path.join(STAR_DIR, "Fact_Titulos.csv"))
    cache = load_or_seed_cache()
    pending = [
        r for r in fact[["show_id", "title", "type", "release_year"]].to_dict("records")
        if str(r["show_id"]) not in cache
    ]

    print(f"[INICIO] Total catálogo: {len(fact):,} | Ya en caché: {len(cache):,} | Pendientes: {len(pending):,}", flush=True)
    t0 = time.monotonic()
    done = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        batch_size = 250
        for start in range(0, len(pending), batch_size):
            batch = pending[start:start + batch_size]
            for sid, enr, tal in ex.map(fetch_one, batch):
                cache[str(sid)] = {"enriched": enr, "talent": tal}
                done += 1
            save_cache(cache)
            elapsed = time.monotonic() - t0
            rate = done / max(elapsed, 0.1)
            eta_min = (len(pending) - done) / max(rate, 0.1) / 60.0
            print(f"[CHECKPOINT] {len(cache):,}/{len(fact):,} ({len(cache)/len(fact)*100:.1f}%) | {rate:.1f} tit/s | ETA: {eta_min:.1f} min", flush=True)

    # Consolidar resultados
    enriched_rows = []
    talent_rows = []
    for v in cache.values():
        if v.get("enriched"):
            enriched_rows.append(v["enriched"])
            talent_rows.extend(v.get("talent", []))

    df_enr = pd.DataFrame(enriched_rows)
    df_tal = pd.DataFrame(talent_rows)

    df_enr.to_csv(os.path.join(STAR_DIR, "Fact_TMDB_Enriquecido.csv"), index=False, encoding="utf-8-sig")
    df_tal.to_csv(os.path.join(STAR_DIR, "Dim_Talento_TMDB.csv"), index=False, encoding="utf-8-sig")

    # Agregar flags a Fact_Titulos.csv
    tmdb_ids = set(df_enr["show_id"].astype(str)) if len(df_enr) else set()
    box_ids = set(df_enr[df_enr["revenue_usd"] > 0]["show_id"].astype(str)) if len(df_enr) else set()
    fact["tiene_tmdb"] = fact["show_id"].astype(str).apply(lambda x: "Sí" if x in tmdb_ids else "No")
    fact["tiene_taquilla"] = fact["show_id"].astype(str).apply(lambda x: "Sí" if x in box_ids else "No")
    fact.to_csv(os.path.join(STAR_DIR, "Fact_Titulos.csv"), index=False, encoding="utf-8-sig")

    # Exportar Excel Maestro
    excel_ok = False
    try:
        with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl") as writer:
            fact.to_excel(writer, sheet_name="Fact_Titulos", index=False)
            df_enr.to_excel(writer, sheet_name="Fact_TMDB_Enriquecido", index=False)
            df_tal.to_excel(writer, sheet_name="Dim_Talento_TMDB", index=False)
        excel_ok = True
    except Exception as e:
        print(f"[WARN] No se pudo escribir Excel maestro: {e}", flush=True)

    total_min = (time.monotonic() - t0) / 60.0
    print("[FINALIZADO]", json.dumps({
        "duracion_min": round(total_min, 2),
        "titulos_enriquecidos": len(df_enr),
        "cobertura_pct": round(len(df_enr) / len(fact) * 100, 1),
        "con_portada_hd": int((df_enr["poster_url"].fillna("") != "").sum()) if len(df_enr) else 0,
        "con_presupuesto": int((df_enr["budget_usd"] > 0).sum()) if len(df_enr) else 0,
        "con_taquilla": int((df_enr["revenue_usd"] > 0).sum()) if len(df_enr) else 0,
        "registros_talento": len(df_tal),
        "excel_maestro": EXCEL_PATH if excel_ok else "No generado (falta openpyxl)",
    }, indent=2, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
