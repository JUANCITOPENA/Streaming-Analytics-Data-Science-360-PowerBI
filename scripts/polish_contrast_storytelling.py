"""
Pulido quirúrgico de contraste brillante (adiós grises tenues) y subtítulos de storytelling
en gráficos nativos y medidas HTML de Streaming_Analytics_DS_PBI.
"""

import glob
import json
import os

PBIP = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI\pbip"
MED_PATH = os.path.join(PBIP, "Streaming_Analytics_DS_PBI.SemanticModel", "definition", "tables", "_Medidas.tmdl")
PAGES_DIR = os.path.join(PBIP, "Streaming_Analytics_DS_PBI.Report", "definition", "pages")
THEME_PATH = os.path.join(PBIP, "Streaming_Analytics_DS_PBI.Report", "StaticResources", "SharedResources", "BaseThemes", "NetflixExecutiveDark2026.json")

# 1. Subir contraste de grises tenues en medidas HTML (_Medidas.tmdl)
med_txt = open(MED_PATH, "r", encoding="utf-8").read()
med_txt = med_txt.replace("#64748B", "#CBD5E1").replace("#94A3B8", "#E2E8F0")
with open(MED_PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(med_txt)

# 2. Actualizar tema base para que ejes, leyendas y etiquetas sean siempre blancos/claros
if os.path.exists(THEME_PATH):
    theme = json.load(open(THEME_PATH, encoding="utf-8"))
    theme["foreground"] = "#FFFFFF"
    theme["foregroundNeutralSecondary"] = "#E2E8F0"
    theme["foregroundNeutralTertiary"] = "#CBD5E1"
    vs = theme.setdefault("visualStyles", {})
    vs["*"] = {
        "*": {
            "background": [{"color": {"solid": {"color": "#111827"}}, "transparency": 0}],
            "border": [{"color": {"solid": {"color": "#1F2937"}}, "show": True, "radius": 10}],
            "title": [{"fontColor": {"solid": {"color": "#FFFFFF"}}, "bold": True}],
            "subTitle": [{"fontColor": {"solid": {"color": "#38BDF8"}}}],
            "categoryAxis": [{"labelColor": {"solid": {"color": "#F8FAFC"}}, "titleColor": {"solid": {"color": "#E2E8F0"}}}],
            "valueAxis": [{"labelColor": {"solid": {"color": "#F8FAFC"}}, "titleColor": {"solid": {"color": "#E2E8F0"}}}],
            "legend": [{"labelColor": {"solid": {"color": "#F8FAFC"}}, "titleColor": {"solid": {"color": "#FFFFFF"}}}],
            "labels": [{"color": {"solid": {"color": "#FFFFFF"}}}],
        }
    }
    json.dump(theme, open(THEME_PATH, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

# 3. Subtítulos storytelling concisos + etiquetas blancas brillantes en visuales nativos
SUBTITLES = {
    "v_trend": "Aceleración del catálogo desde 2016 con dominio del cine (69.6%)",
    "v_genre": "Dramas Internacionales y Comedias concentran la mayor oferta",
    "v_aud": "Más del 45% apunta a audiencia adulta (TV-MA / R)",
    "v_country": "EE. UU., India y Reino Unido lideran la producción global",
    "v_scatter": "8 clusters semánticos separados por sinopsis y género (TF-IDF + SVD)",
    "v_tone": "Predominio de drama equilibrado frente a narrativas oscuras o ligeras",
    "v_prod_rev": "Grandes estudios lideran la recaudación Box Office acumulada",
    "v_bud_rev": "Relación inversión vs. taquilla: identifica éxitos de alto ROI",
    "v_trend_p6": "Picos estacionales de producción navideña en la última década",
    "v_trend_p7": "Crecimiento sostenido del cine de terror por su alto retorno",
    "v_trend_p8": "Auge reciente de historias sobre IA, algoritmos y futuro tech",
    "v_trend_p9": "Expansión constante del catálogo familiar y animado",
}

CHART_TYPES = {"lineChart", "clusteredBarChart", "donutChart", "scatterChart"}
updated = 0

for p in sorted(glob.glob(os.path.join(PAGES_DIR, "**", "visual.json"), recursive=True)):
    d = json.load(open(p, encoding="utf-8"))
    vis = d.get("visual", {})
    vt = vis.get("visualType")
    vid = d.get("name", "")

    if vt in CHART_TYPES:
        objs = vis.setdefault("objects", {})
        if vt in {"clusteredBarChart", "donutChart"}:
            objs["labels"] = [{"properties": {
                "show": {"expr": {"Literal": {"Value": "true"}}},
                "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}},
                "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}},
            }}]
        if vt in {"lineChart", "clusteredBarChart", "scatterChart"}:
            objs["categoryAxis"] = [{"properties": {
                "labelColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#F8FAFC'"}}}}},
            }}]
            objs["valueAxis"] = [{"properties": {
                "labelColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#F8FAFC'"}}}}},
            }}]
        if vt in {"lineChart", "donutChart", "scatterChart"}:
            objs["legend"] = [{"properties": {
                "labelColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#F8FAFC'"}}}}},
            }}]

        if vid in SUBTITLES:
            vco = vis.setdefault("visualContainerObjects", {})
            vco["subTitle"] = [{"properties": {
                "show": {"expr": {"Literal": {"Value": "true"}}},
                "text": {"expr": {"Literal": {"Value": f"'{SUBTITLES[vid]}'"}}},
                "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#38BDF8'"}}}}},
                "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}},
            }}]
        updated += 1
        json.dump(d, open(p, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

    elif vt == "tableEx":
        objs = vis.setdefault("objects", {})
        objs.setdefault("values", [{"properties": {}}])
        objs["values"][0]["properties"]["fontColorPrimary"] = {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}}
        objs["values"][0]["properties"]["fontColorSecondary"] = {"solid": {"color": {"expr": {"Literal": {"Value": "'#F1F5F9'"}}}}}
        objs.setdefault("columnHeaders", [{"properties": {}}])
        objs["columnHeaders"][0]["properties"]["fontColor"] = {"solid": {"color": {"expr": {"Literal": {"Value": "'#38BDF8'"}}}}}
        updated += 1
        json.dump(d, open(p, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

print(f"Contraste brillante y storytelling aplicados en {updated} visuales nativos + tema + medidas HTML.")
