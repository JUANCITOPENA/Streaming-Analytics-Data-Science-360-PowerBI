"""Agrega el botón nativo universal '🧹 Limpiar Filtros' (ClearAllSlicers) en la barra superior de las 11 páginas."""
import json
import os

PAGES_DIR = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI\pbip\Streaming_Analytics_DS_PBI.Report\definition\pages"

TARGET_PAGES = [
    "p1_resumen", "p2_ciencia_datos", "p3_recomendador", "p4_finanzas_tmdb",
    "p5_elenco_fotos", "p6_navidad", "p7_terror", "p8_ia_tech",
    "p9_animadas", "p10_hallazgos", "p11_autor",
]

for pid in TARGET_PAGES:
    vdir = os.path.join(PAGES_DIR, pid, "visuals", f"v_clear_{pid}")
    os.makedirs(vdir, exist_ok=True)
    btn = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.5.0/schema.json",
        "name": f"v_clear_{pid}",
        "position": {"x": 918, "y": 12, "z": 900, "height": 34, "width": 138, "tabOrder": 900},
        "visual": {
            "visualType": "actionButton",
            "objects": {
                "icon": [
                    {"properties": {"shapeType": {"expr": {"Literal": {"Value": "'blank'"}}}}, "selector": {"id": "default"}}
                ],
                "text": [
                    {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}}},
                    {
                        "properties": {
                            "text": {"expr": {"Literal": {"Value": "'🧹 Limpiar Filtros'"}}},
                            "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}},
                            "bold": {"expr": {"Literal": {"Value": "true"}}},
                            "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}},
                            "fontFamily": {"expr": {"Literal": {"Value": "'Segoe UI'"}}},
                            "horizontalAlignment": {"expr": {"Literal": {"Value": "'center'"}}},
                        },
                        "selector": {"id": "default"},
                    },
                ],
                "fill": [
                    {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}}},
                    {"properties": {"fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#7F1D1D'"}}}}}, "transparency": {"expr": {"Literal": {"Value": "10D"}}}}, "selector": {"id": "default"}},
                    {"properties": {"fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#E50914'"}}}}}, "transparency": {"expr": {"Literal": {"Value": "0D"}}}}, "selector": {"id": "hover"}},
                ],
                "outline": [
                    {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}}},
                    {"properties": {"lineColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#E50914'"}}}}}, "weight": {"expr": {"Literal": {"Value": "1D"}}}}, "selector": {"id": "default"}},
                    {"properties": {"lineColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}}, "weight": {"expr": {"Literal": {"Value": "1.5D"}}}}, "selector": {"id": "hover"}},
                ],
                "shape": [{"properties": {"tileShape": {"expr": {"Literal": {"Value": "'rectangle'"}}}, "roundEdge": {"expr": {"Literal": {"Value": "16L"}}}}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "visualLink": [{
                    "properties": {
                        "show": {"expr": {"Literal": {"Value": "true"}}},
                        "type": {"expr": {"Literal": {"Value": "'ClearAllSlicers'"}}},
                    }
                }],
            },
        },
    }
    json.dump(btn, open(os.path.join(vdir, "visual.json"), "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

print(f"Botón universal ClearAllSlicers agregado en {len(TARGET_PAGES)} páginas.")
