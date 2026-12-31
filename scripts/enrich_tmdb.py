"""
Enriquecedor Concurrente TMDb API -> Modelo Estrella Power BI
Extrae: Portadas HD, Backdrops, Presupuesto (Budget), Taquilla (Revenue), ROI,
Rating TMDb, Popularidad, Productoras, Elenco + Personajes + Directores + Productores con Fotos.
Seguridad: Lee TMDB_API_KEY exclusivamente desde .env (Zero Trust).
"""

import argparse
import concurrent.futures
import json
import os
import urllib.parse
import urllib.request
import pandas as pd

BASE_DIR = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI"
ENV_PATH = os.path.join(BASE_DIR, ".env")
STAR_DIR = os.path.join(BASE_DIR, "data", "model_star")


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


def tmdb_get(endpoint: str, params: dict | None = None) -> dict | None:
    q = {"api_key": API_KEY, "language": "es-MX"}
    if params:
        q.update(params)
    url = f"{API_BASE}{endpoint}?{urllib.parse.urlencode(q)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "JPV-Streaming-Analytics/1.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def enrich_row(row: dict) -> tuple[dict | None, list[dict]]:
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
        # Fallback sin año
        res = tmdb_get(search_ep, {"query": title})
    if not res or not res.get("results"):
        return None, []

    item = res["results"][0]
    tmdb_id = item.get("id")
    if not tmdb_id:
        return None, []

    detail_ep = f"/movie/{tmdb_id}" if is_movie else f"/tv/{tmdb_id}"
    det = tmdb_get(detail_ep, {"append_to_response": "credits"})
    if not det:
        return None, []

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

    # Extraer Top 5 Actores (con personaje y foto) + Director + Productor (con foto)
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

    return enriched, talent_rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=200)
    args = parser.parse_args()

    if not API_KEY:
        raise RuntimeError("Falta TMDB_API_KEY en .env")

    fact = pd.read_csv(os.path.join(STAR_DIR, "Fact_Titulos.csv"))
    # Seleccionar muestra balanceada de películas y series recientes/populares (con prioridad a películas con posible taquilla + series)
    movies = fact[(fact["type"] == "Movie") & (fact["release_year"] >= 2005)].head(int(args.limit * 0.7))
    shows = fact[(fact["type"] == "TV Show") & (fact["release_year"] >= 2015)].head(int(args.limit * 0.3))
    sample = pd.concat([movies, shows], ignore_index=True).drop_duplicates(subset=["show_id"])
    rows = sample[["show_id", "title", "type", "release_year"]].to_dict("records")

    print(f"[1/3] Enriqueciendo {len(rows)} títulos con TMDb API (12 hilos)...")
    enriched_list = []
    talent_list = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        for enr, tal in ex.map(enrich_row, rows):
            if enr:
                enriched_list.append(enr)
                talent_list.extend(tal)

    df_enr = pd.DataFrame(enriched_list)
    df_tal = pd.DataFrame(talent_list)

    # También guardar perfiles de usuario provistos
    df_perfiles = pd.DataFrame([
        {"perfil_id": 1, "nombre": "Developer", "tipo": "adulto", "avatar_url": "https://avatars.githubusercontent.com/u/38921558?v=4"},
        {"perfil_id": 2, "nombre": "Peque", "tipo": "infantil", "avatar_url": "https://images2-megamedia.cdn.mdstrm.com/etcetera/2020/12/11/13881_1_5fd3dccfad2e2.jpg?d=500x500"},
    ])

    print("[2/3] Exportando tablas enriquecidas a data/model_star/ ...")
    df_enr.to_csv(os.path.join(STAR_DIR, "Fact_TMDB_Enriquecido.csv"), index=False, encoding="utf-8-sig")
    df_tal.to_csv(os.path.join(STAR_DIR, "Dim_Talento_TMDB.csv"), index=False, encoding="utf-8-sig")
    df_perfiles.to_csv(os.path.join(STAR_DIR, "Dim_Perfiles.csv"), index=False, encoding="utf-8-sig")

    with_budget = int((df_enr["budget_usd"] > 0).sum()) if len(df_enr) else 0
    with_revenue = int((df_enr["revenue_usd"] > 0).sum()) if len(df_enr) else 0
    with_poster = int((df_enr["poster_url"] != "").sum()) if len(df_enr) else 0
    with_photo = int((df_tal["profile_url"] != "").sum()) if len(df_tal) else 0

    print("[3/3] Resumen TMDb:")
    print(json.dumps({
        "titulos_enriquecidos": len(df_enr),
        "con_portada_hd": with_poster,
        "con_presupuesto": with_budget,
        "con_taquilla": with_revenue,
        "registros_talento_elenco": len(df_tal),
        "talentos_con_foto": with_photo,
        "total_budget_usd": int(df_enr["budget_usd"].sum()) if len(df_enr) else 0,
        "total_revenue_usd": int(df_enr["revenue_usd"].sum()) if len(df_enr) else 0,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
