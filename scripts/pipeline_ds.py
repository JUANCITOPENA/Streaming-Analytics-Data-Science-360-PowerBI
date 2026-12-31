"""
Pipeline de Ingeniería de Datos + Ciencia de Datos (NLP, Clustering K-Means/SVD, Recomendador)
Proyecto: Streaming Analytics & Data Science (Netflix 8,807 títulos -> Modelo Estrella Power BI)
Autor: Ing. Juancito Peña Vizcaíno (JPV Pro)
"""

import json
import os
import re
import numpy as np
import pandas as pd
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

BASE_DIR = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI"
RAW_CSV = os.path.join(BASE_DIR, "data", "extracted", "zip_2_netflix_data_csv", "netflix_data.csv")
OUT_DIR = os.path.join(BASE_DIR, "data", "model_star")
os.makedirs(OUT_DIR, exist_ok=True)


def classify_audience(rating: str) -> str:
    if not isinstance(rating, str) or not rating.strip():
        return "Sin Clasificar"
    r = rating.strip().upper()
    if r in {"TV-Y", "TV-Y7", "TV-Y7-FV", "G", "TV-G"}:
        return "Infantil (Kids)"
    if r in {"PG", "TV-PG", "PG-13", "TV-14"}:
        return "Juvenil / Familiar (Teens)"
    if r in {"R", "TV-MA", "NC-17"}:
        return "Adultos (18+)"
    return "Sin Clasificar"


def score_tone(text: str) -> tuple[float, str]:
    """Análisis léxico ligero de tono de sinopsis (sin descargas externas)."""
    if not isinstance(text, str):
        return 0.0, "Neutro"
    t = text.lower()
    dark_words = {
        "murder", "killer", "crime", "death", "dead", "war", "dark", "blood",
        "horror", "haunted", "ghost", "terror", "prison", "drug", "cartel",
        "revenge", "sinister", "evil", "tragic", "nightmare", "serial", "assassin"
    }
    light_words = {
        "love", "comedy", "funny", "hilarious", "heartwarming", "friendship",
        "dream", "joy", "happy", "romantic", "romance", "adventure", "magic",
        "music", "family", "inspiring", "celebrate", "wedding", "fun", "charming"
    }
    tokens = set(re.findall(r"[a-z]+", t))
    pos = len(tokens & light_words)
    neg = len(tokens & dark_words)
    score = round((pos - neg) / max(1, pos + neg), 3)
    if score >= 0.25:
        return score, "Ligero / Positivo"
    if score <= -0.25:
        return score, "Oscuro / Tenso"
    return score, "Drama / Equilibrado"


def split_clean(val) -> list[str]:
    if not isinstance(val, str) or not val.strip():
        return []
    return [x.strip() for x in val.split(",") if x.strip()]


def main():
    print("[1/6] Cargando dataset principal...")
    df = pd.read_csv(RAW_CSV)
    print(f"      Registros cargados: {len(df):,}")

    # 1. Limpieza de columnas clave
    df["show_id"] = df["show_id"].astype(str).str.strip()
    df["type"] = df["type"].fillna("Unknown").str.strip()
    df["title"] = df["title"].fillna("Sin Título").str.strip()
    df["description"] = df["description"].fillna("").str.strip()

    # Corregir los 3 registros donde rating tenía duración ("74 min", etc.)
    bad_rating_mask = df["rating"].astype(str).str.contains("min", case=False, na=False)
    df.loc[bad_rating_mask & df["duration"].isna(), "duration"] = df.loc[bad_rating_mask, "rating"]
    df.loc[bad_rating_mask, "rating"] = np.nan

    df["rating"] = df["rating"].fillna("UR").str.strip()
    df["audience_segment"] = df["rating"].apply(classify_audience)

    # Fechas y lag de adquisición
    df["date_added_dt"] = pd.to_datetime(df["date_added"].astype(str).str.strip(), errors="coerce")
    df["date_added_iso"] = df["date_added_dt"].dt.strftime("%Y-%m-%d")
    df["year_added"] = df["date_added_dt"].dt.year.astype("Int64")
    df["month_added"] = df["date_added_dt"].dt.month.astype("Int64")

    raw_lag = df["year_added"] - df["release_year"]
    df["acquisition_lag_years"] = raw_lag.clip(lower=0)
    df["is_same_year_release"] = (raw_lag <= 0).fillna(False)

    # Duración numérica
    df["duration_raw"] = df["duration"].fillna("Desconocida").str.strip()
    df["duration_minutes"] = np.where(
        df["type"] == "Movie",
        pd.to_numeric(df["duration_raw"].str.extract(r"(\d+)")[0], errors="coerce"),
        np.nan,
    )
    df["seasons_count"] = np.where(
        df["type"] == "TV Show",
        pd.to_numeric(df["duration_raw"].str.extract(r"(\d+)")[0], errors="coerce"),
        np.nan,
    )

    # Multivaluados y conteos
    genres_list = df["listed_in"].apply(split_clean)
    countries_list = df["country"].apply(split_clean)
    directors_list = df["director"].apply(split_clean)
    cast_list = df["cast"].apply(split_clean)

    df["primary_genre"] = genres_list.apply(lambda x: x[0] if x else "Sin Género")
    df["primary_country"] = countries_list.apply(lambda x: x[0] if x else "Desconocido")
    df["genre_count"] = genres_list.apply(len)
    df["country_count"] = countries_list.apply(len)
    df["director_count"] = directors_list.apply(len)
    df["cast_count"] = cast_list.apply(len)

    # Tono de sinopsis
    tones = df["description"].apply(score_tone)
    df["sentiment_polarity"] = [t[0] for t in tones]
    df["tone_label"] = [t[1] for t in tones]

    # 2. NLP + Clustering Temático (TF-IDF + K-Means + SVD 2D)
    print("[2/6] Entrenando vectorizador TF-IDF + Clustering K-Means (8 clusters) + SVD 2D...")
    corpus = (
        df["listed_in"].fillna("") + " " +
        df["listed_in"].fillna("") + " " +
        df["type"].fillna("") + " " +
        df["description"].fillna("")
    )
    tfidf = TfidfVectorizer(stop_words="english", max_features=6000, ngram_range=(1, 2), min_df=3)
    X_tfidf = tfidf.fit_transform(corpus)

    n_clusters = 8
    kmeans = MiniBatchKMeans(n_clusters=n_clusters, random_state=42, batch_size=1024, n_init=10)
    df["cluster_id"] = kmeans.fit_predict(X_tfidf)

    # Extraer top keywords por cluster para nombres legibles
    terms = np.array(tfidf.get_feature_names_out())
    order_centroids = kmeans.cluster_centers_.argsort()[:, ::-1]
    cluster_rows = []
    cluster_name_map = {}
    for cid in range(n_clusters):
        top_kw = [terms[ind] for ind in order_centroids[cid, :6]]
        kw_str = ", ".join(top_kw)
        # Nombre corto descriptivo basado en las 2 keywords principales
        short_label = f"C{cid + 1}: {top_kw[0].title()} & {top_kw[1].title()}"
        cluster_name_map[cid] = short_label
        cluster_rows.append({
            "cluster_id": cid,
            "cluster_name": short_label,
            "top_keywords": kw_str,
            "titles_count": int((df["cluster_id"] == cid).sum()),
        })
    df["cluster_name"] = df["cluster_id"].map(cluster_name_map)
    dim_clusters = pd.DataFrame(cluster_rows)

    # SVD 2D para scatter plot de clusters en Power BI
    svd = TruncatedSVD(n_components=2, random_state=42)
    coords = svd.fit_transform(X_tfidf)
    df["svd_x"] = np.round(coords[:, 0], 4)
    df["svd_y"] = np.round(coords[:, 1], 4)

    # 3. Motor de Recomendación (Top 5 similitudes por título en bloques)
    print("[3/6] Calculando motor de recomendación Top-5 (Cosine Similarity en bloques)...")
    rec_records = []
    n_items = len(df)
    batch_size = 500
    show_ids = df["show_id"].values
    titles = df["title"].values
    types = df["type"].values
    years = df["release_year"].values
    ratings = df["rating"].values
    p_genres = df["primary_genre"].values

    for start in range(0, n_items, batch_size):
        end = min(start + batch_size, n_items)
        sim_block = linear_kernel(X_tfidf[start:end], X_tfidf)
        for i_local in range(end - start):
            i_global = start + i_local
            row_sim = sim_block[i_local]
            row_sim[i_global] = -1.0  # excluir el mismo título
            top_idx = np.argpartition(row_sim, -5)[-5:]
            top_idx = top_idx[np.argsort(row_sim[top_idx])[::-1]]
            for rank, idx in enumerate(top_idx, start=1):
                rec_records.append((
                    show_ids[i_global],
                    rank,
                    show_ids[idx],
                    titles[idx],
                    types[idx],
                    int(years[idx]),
                    ratings[idx],
                    p_genres[idx],
                    round(float(row_sim[idx]), 4),
                ))

    fact_recs = pd.DataFrame(
        rec_records,
        columns=[
            "show_id", "rec_rank", "rec_show_id", "rec_title", "rec_type",
            "rec_release_year", "rec_rating", "rec_primary_genre", "similarity_score"
        ],
    )

    # 4. Tablas Puente (Kimball Star Schema)
    print("[4/6] Construyendo tablas puente (Género, País, Director, Elenco) y Dim_Calendario...")
    bridge_genero = pd.DataFrame(
        [(sid, g) for sid, gs in zip(df["show_id"], genres_list) for g in gs],
        columns=["show_id", "genre"],
    )
    bridge_pais = pd.DataFrame(
        [(sid, c) for sid, cs in zip(df["show_id"], countries_list) for c in cs],
        columns=["show_id", "country"],
    )
    bridge_director = pd.DataFrame(
        [(sid, d) for sid, ds in zip(df["show_id"], directors_list) for d in ds],
        columns=["show_id", "director"],
    )
    bridge_elenco = pd.DataFrame(
        [(sid, a) for sid, cs in zip(df["show_id"], cast_list) for a in cs[:5]],
        columns=["show_id", "actor"],
    )

    min_date = df["date_added_dt"].min()
    max_date = df["date_added_dt"].max()
    cal_dates = pd.date_range(min_date, max_date, freq="D")
    dim_calendario = pd.DataFrame({
        "date": cal_dates.strftime("%Y-%m-%d"),
        "year": cal_dates.year,
        "quarter": "Q" + cal_dates.quarter.astype(str),
        "month_num": cal_dates.month,
        "month_name": cal_dates.strftime("%b"),
        "year_month": cal_dates.strftime("%Y-%m"),
        "day_of_week": cal_dates.day_name(),
    })

    # 5. Exportación UTF-8-SIG (compatible 100% con Power BI Windows)
    print("[5/6] Exportando modelo estrella a data/model_star/ ...")
    fact_cols = [
        "show_id", "type", "title", "release_year", "date_added_iso", "year_added",
        "month_added", "acquisition_lag_years", "is_same_year_release", "rating",
        "audience_segment", "duration_raw", "duration_minutes", "seasons_count",
        "primary_country", "primary_genre", "genre_count", "country_count",
        "director_count", "cast_count", "cluster_id", "cluster_name", "svd_x", "svd_y",
        "sentiment_polarity", "tone_label", "description"
    ]
    fact_titulos = df[fact_cols].rename(columns={"date_added_iso": "date_added"})

    fact_titulos.to_csv(os.path.join(OUT_DIR, "Fact_Titulos.csv"), index=False, encoding="utf-8-sig")
    dim_calendario.to_csv(os.path.join(OUT_DIR, "Dim_Calendario.csv"), index=False, encoding="utf-8-sig")
    dim_clusters.to_csv(os.path.join(OUT_DIR, "Dim_Clusters.csv"), index=False, encoding="utf-8-sig")
    bridge_genero.to_csv(os.path.join(OUT_DIR, "Bridge_Genero.csv"), index=False, encoding="utf-8-sig")
    bridge_pais.to_csv(os.path.join(OUT_DIR, "Bridge_Pais.csv"), index=False, encoding="utf-8-sig")
    bridge_director.to_csv(os.path.join(OUT_DIR, "Bridge_Director.csv"), index=False, encoding="utf-8-sig")
    bridge_elenco.to_csv(os.path.join(OUT_DIR, "Bridge_Elenco.csv"), index=False, encoding="utf-8-sig")
    fact_recs.to_csv(os.path.join(OUT_DIR, "Fact_Recomendaciones.csv"), index=False, encoding="utf-8-sig")

    # 6. Resumen de métricas
    summary = {
        "total_titles": int(len(fact_titulos)),
        "movies": int((fact_titulos["type"] == "Movie").sum()),
        "tv_shows": int((fact_titulos["type"] == "TV Show").sum()),
        "avg_movie_min": round(float(fact_titulos["duration_minutes"].mean()), 1),
        "avg_seasons": round(float(fact_titulos["seasons_count"].mean()), 2),
        "avg_lag_years": round(float(fact_titulos["acquisition_lag_years"].mean()), 2),
        "clusters": cluster_rows,
        "bridge_rows": {
            "Bridge_Genero": int(len(bridge_genero)),
            "Bridge_Pais": int(len(bridge_pais)),
            "Bridge_Director": int(len(bridge_director)),
            "Bridge_Elenco": int(len(bridge_elenco)),
            "Fact_Recomendaciones": int(len(fact_recs)),
            "Dim_Calendario": int(len(dim_calendario)),
        },
        "avg_top1_similarity": round(float(fact_recs[fact_recs["rec_rank"] == 1]["similarity_score"].mean()), 4),
    }
    with open(os.path.join(OUT_DIR, "ml_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("[6/6] Pipeline completado con éxito.")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
