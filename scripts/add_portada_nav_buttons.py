"""Agrega los 11 botones de navegación directa con emoji y nombre exacto en p0_portada."""
import json
import os
import shutil

P0_V = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI\pbip\Streaming_Analytics_DS_PBI.Report\definition\pages\p0_portada\visuals"

# 1. Ajustar altura de v_portada_hero para dejar espacio limpio a los 11 botones
hero_path = os.path.join(P0_V, "v_portada_hero", "visual.json")
hero = json.load(open(hero_path, encoding="utf-8"))
hero["position"].update({"x": 48, "y": 24, "height": 468, "width": 640})
json.dump(hero, open(hero_path, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

# 2. Quitar el botón único anterior
old_btn = os.path.join(P0_V, "v_portada_btn")
if os.path.isdir(old_btn):
    shutil.rmtree(old_btn)

# 3. Crear los 11 botones de navegación (grid 4x3 en zona inferior izquierda)
nav_items = [
    ("p1_resumen", "📊 Resumen"),
    ("p2_ciencia_datos", "🧠 NLP & ML"),
    ("p3_recomendador", "🤖 IA Match"),
    ("p4_finanzas_tmdb", "💰 Taquilla"),
    ("p5_elenco_fotos", "🎬 Elenco HD"),
    ("p6_navidad", "🎄 Navidad"),
    ("p7_terror", "👻 Terror"),
    ("p8_ia_tech", "🤖 IA & Tech"),
    ("p9_animadas", "🧸 Animadas"),
    ("p10_hallazgos", "🎯 Hallazgos"),
    ("p11_autor", "👤 Autor"),
]

start_x, start_y = 48, 508
bw, bh, gx, gy = 152, 46, 10, 10

for idx, (target_page, label) in enumerate(nav_items):
    col = idx % 4
    row = idx // 4
    x = start_x + col * (bw + gx)
    y = start_y + row * (bh + gy)
    vid = f"v_p0_nav_{idx + 1:02d}"
    vdir = os.path.join(P0_V, vid)
    os.makedirs(vdir, exist_ok=True)

    is_primary = (idx == 0)
    fill_def = "'#E50914'" if is_primary else "'#0F172A'"
    fill_hov = "'#B91C1C'" if is_primary else "'#E50914'"
    line_def = "'#E50914'" if is_primary else "'#334155'"

    btn_json = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.5.0/schema.json",
        "name": vid,
        "position": {"x": x, "y": y, "z": 200 + idx, "height": bh, "width": bw, "tabOrder": 200 + idx},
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
                            "text": {"expr": {"Literal": {"Value": f"'{label}'"}}},
                            "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}},
                            "bold": {"expr": {"Literal": {"Value": "true"}}},
                            "fontSize": {"expr": {"Literal": {"Value": "9.5D"}}},
                            "fontFamily": {"expr": {"Literal": {"Value": "'Segoe UI'"}}},
                            "horizontalAlignment": {"expr": {"Literal": {"Value": "'left'"}}},
                        },
                        "selector": {"id": "default"},
                    },
                ],
                "fill": [
                    {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}}},
                    {"properties": {"fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": fill_def}}}}}, "transparency": {"expr": {"Literal": {"Value": "10D"}}}}, "selector": {"id": "default"}},
                    {"properties": {"fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": fill_hov}}}}}, "transparency": {"expr": {"Literal": {"Value": "0D"}}}}, "selector": {"id": "hover"}},
                ],
                "outline": [
                    {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}}},
                    {"properties": {"lineColor": {"solid": {"color": {"expr": {"Literal": {"Value": line_def}}}}}, "weight": {"expr": {"Literal": {"Value": "1D"}}}}, "selector": {"id": "default"}},
                    {"properties": {"lineColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}}, "weight": {"expr": {"Literal": {"Value": "1.5D"}}}}, "selector": {"id": "hover"}},
                ],
                "shape": [{"properties": {"tileShape": {"expr": {"Literal": {"Value": "'rectangle'"}}}, "roundEdge": {"expr": {"Literal": {"Value": "12L"}}}}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "visualLink": [{
                    "properties": {
                        "show": {"expr": {"Literal": {"Value": "true"}}},
                        "type": {"expr": {"Literal": {"Value": "'PageNavigation'"}}},
                        "navigationSection": {"expr": {"Literal": {"Value": f"'{target_page}'"}}},
                    }
                }],
            },
        },
    }
    json.dump(btn_json, open(os.path.join(vdir, "visual.json"), "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

print(f"11 botones de navegación creados en p0_portada.")
