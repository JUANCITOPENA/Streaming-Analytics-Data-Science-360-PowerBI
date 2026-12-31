"""Actualización quirúrgica de pageNavigator (hover contraste AAA + alineación izquierda)."""
import glob
import json
import os

BASE = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI\pbip\Streaming_Analytics_DS_PBI.Report\definition\pages"

NAV_OBJECTS = {
    "layout": [{"properties": {
        "orientation": {"expr": {"Literal": {"Value": "1D"}}},
        "cellPadding": {"expr": {"Literal": {"Value": "3D"}}},
    }}],
    "text": [
        {"properties": {
            "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}},
            "horizontalAlignment": {"expr": {"Literal": {"Value": "'left'"}}},
            "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#E2E8F0'"}}}}},
        }, "selector": {"id": "default"}},
        {"properties": {
            "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}},
            "bold": {"expr": {"Literal": {"Value": "true"}}},
            "horizontalAlignment": {"expr": {"Literal": {"Value": "'left'"}}},
            "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}},
        }, "selector": {"id": "hover"}},
        {"properties": {
            "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}},
            "bold": {"expr": {"Literal": {"Value": "true"}}},
            "horizontalAlignment": {"expr": {"Literal": {"Value": "'left'"}}},
            "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}},
        }, "selector": {"id": "selected"}},
    ],
    "fill": [
        {"properties": {"fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#111827'"}}}}}}, "selector": {"id": "default"}},
        {"properties": {"fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#1E293B'"}}}}}}, "selector": {"id": "hover"}},
        {"properties": {"fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#E50914'"}}}}}}, "selector": {"id": "selected"}},
    ],
    "outline": [
        {"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}, "selector": {"id": "default"}},
        {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "lineColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#38BDF8'"}}}}}}, "selector": {"id": "hover"}},
    ],
}

cnt = 0
for p in sorted(glob.glob(os.path.join(BASE, "**", "visual.json"), recursive=True)):
    with open(p, "r", encoding="utf-8") as f:
        d = json.load(f)
    vis = d.get("visual", {})
    if vis.get("visualType") != "pageNavigator":
        continue
    vis["objects"] = NAV_OBJECTS
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
    cnt += 1

print(f"pageNavigator actualizados: {cnt}")
