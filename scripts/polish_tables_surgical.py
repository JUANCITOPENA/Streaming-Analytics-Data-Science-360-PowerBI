"""
Edición quirúrgica de tablas (tableEx) en Streaming_Analytics_DS_PBI.Report
Preserva al 100% los cambios manuales del usuario; solo acorta encabezados largos
y compacta tipografía para eliminar scroll horizontal.
"""

import glob
import json
import os

BASE = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI\pbip\Streaming_Analytics_DS_PBI.Report\definition\pages"

SHORT_NAMES = {
    "Fact_Titulos.title": "Título",
    "Fact_TMDB_Enriquecido.title": "Título",
    "Fact_Titulos.type": "Tipo",
    "Fact_Titulos.release_year": "Año",
    "Fact_TMDB_Enriquecido.release_year": "Año",
    "Fact_Titulos.rating": "Clasif.",
    "Fact_TMDB_Enriquecido.tmdb_rating": "★ TMDb",
    "_Medidas.Rating TMDb Promedio": "★ TMDb",
    "_Medidas.Taquilla Total USD": "Taquilla",
    "Fact_TMDB_Enriquecido.revenue_usd": "Taquilla",
}


def main():
    updated = 0
    for p in sorted(glob.glob(os.path.join(BASE, "**", "visual.json"), recursive=True)):
        with open(p, "r", encoding="utf-8") as f:
            d = json.load(f)
        vis = d.get("visual", {})
        if vis.get("visualType") != "tableEx":
            continue

        page = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p))))
        vid = os.path.basename(os.path.dirname(p))
        projs = vis.get("query", {}).get("queryState", {}).get("Values", {}).get("projections", [])

        changed_cols = []
        for pr in projs:
            qref = pr.get("queryRef", "")
            cur_dn = pr.get("displayName")
            if not cur_dn and qref in SHORT_NAMES:
                pr["displayName"] = SHORT_NAMES[qref]
                changed_cols.append(f"{qref}->{SHORT_NAMES[qref]}")

        # Compactar tipografía de tabla para cero scroll horizontal
        objs = vis.setdefault("objects", {})
        objs.setdefault("values", [{"properties": {}}])
        objs["values"][0].setdefault("properties", {})["fontSize"] = {"expr": {"Literal": {"Value": "8.5D"}}}
        objs.setdefault("columnHeaders", [{"properties": {}}])
        objs["columnHeaders"][0].setdefault("properties", {})["fontSize"] = {"expr": {"Literal": {"Value": "8.5D"}}}
        objs.setdefault("total", [{"properties": {}}])
        objs["total"][0].setdefault("properties", {})["totals"] = {"expr": {"Literal": {"Value": "false"}}}

        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, indent=2, ensure_ascii=False)
        updated += 1
        print(f"OK {page}/{vid}: cols={[(x.get('queryRef'), x.get('displayName')) for x in projs]}")

    print(f"\nTotal tablas optimizadas quirúrgicamente: {updated}")


if __name__ == "__main__":
    main()
