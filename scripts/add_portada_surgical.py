"""
Inyector Quirúrgico de Página de Portada Ejecutiva (p0_portada) con portada_v2_editorial3d.jpg
Preserva al 100% los cambios manuales del usuario en Streaming_Analytics_DS_PBI.pbip.
"""

import json
import os
import shutil
import uuid

BASE = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI"
PBIP = os.path.join(BASE, "pbip")
RP = os.path.join(PBIP, "Streaming_Analytics_DS_PBI.Report")
MED_PATH = os.path.join(PBIP, "Streaming_Analytics_DS_PBI.SemanticModel", "definition", "tables", "_Medidas.tmdl")
PAGES_DIR = os.path.join(RP, "definition", "pages")
REG_DIR = os.path.join(RP, "StaticResources", "RegisteredResources")
REPORT_JSON = os.path.join(RP, "definition", "report.json")


def uid() -> str:
    return str(uuid.uuid4())


def main():
    # 1. Copiar portada_v2_editorial3d.jpg a RegisteredResources
    os.makedirs(REG_DIR, exist_ok=True)
    img_name = "portada_streaming_360.jpg"
    shutil.copy2(os.path.join(BASE, "assets", "portada_v2_editorial3d.jpg"), os.path.join(REG_DIR, img_name))

    # 2. Registrar imagen en report.json
    rj = json.load(open(REPORT_JSON, encoding="utf-8"))
    reg_pkg = next((p for p in rj.get("resourcePackages", []) if p.get("type") == "RegisteredResources"), None)
    if reg_pkg is None:
        reg_pkg = {"name": "RegisteredResources", "type": "RegisteredResources", "items": []}
        rj.setdefault("resourcePackages", []).append(reg_pkg)
    if not any(it.get("path") == img_name for it in reg_pkg["items"]):
        reg_pkg["items"].append({"name": img_name, "path": img_name, "type": "Image"})
    json.dump(rj, open(REPORT_JSON, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

    # 3. Inyectar medida HTML_Portada_Hero en _Medidas.tmdl
    med_txt = open(MED_PATH, "r", encoding="utf-8").read()
    if "HTML_Portada_Hero" not in med_txt:
        portada_measure = f"""
\tmeasure 'HTML_Portada_Hero' =
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:transparent;padding:10px 8px;font-family:Segoe UI,sans-serif;color:#F8FAFC;display:flex;flex-direction:column;justify-content:center;gap:16px;overflow:hidden;'>" &
\t\t\t"<div style='display:inline-flex;align-items:center;gap:8px;width:fit-content;background:rgba(229,9,20,0.18);border:1px solid #E50914;padding:5px 14px;border-radius:20px;font-size:11px;font-weight:800;color:#F87171;letter-spacing:1.2px;text-transform:uppercase;'>POWER BI PBIP · PYTHON ML & NLP · TMDb API</div>" &
\t\t\t"<div><div style='font-size:44px;font-weight:900;line-height:1.05;letter-spacing:-0.5px;color:#FFFFFF;'>STREAMING<br/><span style='color:#E50914;'>ANALYTICS</span> &amp; <span style='color:#F59E0B;'>DATA SCIENCE</span></div>" &
\t\t\t"<div style='font-size:14.5px;color:#CBD5E1;line-height:1.5;margin-top:12px;max-width:560px;'>Plataforma ejecutiva 360° sobre el catálogo global de Netflix enriquecido con TMDb: Clustering NLP, Motor Recomendador IA, Box Office, Elenco HD y Storytelling temático.</div></div>" &
\t\t\t"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:10px;max-width:580px;'>" &
\t\t\t"<div style='background:rgba(15,23,42,0.85);border:1px solid #1E293B;border-top:2.5px solid #E50914;border-radius:10px;padding:10px;'><div style='font-size:18px;font-weight:900;color:#FFF;'>8,807</div><div style='font-size:9.5px;color:#94A3B8;'>TÍTULOS</div></div>" &
\t\t\t"<div style='background:rgba(15,23,42,0.85);border:1px solid #1E293B;border-top:2.5px solid #F59E0B;border-radius:10px;padding:10px;'><div style='font-size:18px;font-weight:900;color:#F59E0B;'>8,477</div><div style='font-size:9.5px;color:#94A3B8;'>PORTADAS HD</div></div>" &
\t\t\t"<div style='background:rgba(15,23,42,0.85);border:1px solid #1E293B;border-top:2.5px solid #10B981;border-radius:10px;padding:10px;'><div style='font-size:18px;font-weight:900;color:#10B981;'>97.1%</div><div style='font-size:9.5px;color:#94A3B8;'>COBERTURA TMDb</div></div>" &
\t\t\t"<div style='background:rgba(15,23,42,0.85);border:1px solid #1E293B;border-top:2.5px solid #38BDF8;border-radius:10px;padding:10px;'><div style='font-size:18px;font-weight:900;color:#38BDF8;'>53.5K</div><div style='font-size:9.5px;color:#94A3B8;'>CRÉDITOS HD</div></div></div>" &
\t\t\t"<div style='display:flex;align-items:center;gap:12px;margin-top:4px;'>" &
\t\t\t"<img src='https://avatars.githubusercontent.com/u/38921558?v=4' style='width:42px;height:42px;border-radius:50%;border:2px solid #E50914;object-fit:cover;'/>" &
\t\t\t"<div><div style='font-size:13px;font-weight:800;color:#F8FAFC;'>Ing. Juancito Peña Vizcaíno</div>" &
\t\t\t"<div style='font-size:11px;color:#94A3B8;'>Data Analyst · Full Stack Dev · AI &amp; API Expert · Líder I+D+i</div></div></div></div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}
"""
        med_txt = med_txt.replace("\tcolumn Dummy", portada_measure + "\n\tcolumn Dummy")
        with open(MED_PATH, "w", encoding="utf-8", newline="\n") as f:
            f.write(med_txt)

    # 4. Crear página p0_portada con fondo portada_streaming_360.jpg
    pdir = os.path.join(PAGES_DIR, "p0_portada")
    v_hero = os.path.join(pdir, "visuals", "v_portada_hero")
    v_btn = os.path.join(pdir, "visuals", "v_portada_btn")
    os.makedirs(v_hero, exist_ok=True)
    os.makedirs(v_btn, exist_ok=True)

    json.dump({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
        "name": "p0_portada",
        "displayName": "🏠 Portada",
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
        "objects": {
            "background": [{
                "properties": {
                    "image": {
                        "image": {
                            "name": {"expr": {"Literal": {"Value": f"'{img_name}'"}}},
                            "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": img_name}}},
                            "scaling": {"expr": {"Literal": {"Value": "'Fill'"}}},
                        }
                    },
                    "transparency": {"expr": {"Literal": {"Value": "0D"}}},
                }
            }]
        },
    }, open(os.path.join(pdir, "page.json"), "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

    json.dump({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.5.0/schema.json",
        "name": "v_portada_hero",
        "position": {"x": 48, "y": 54, "z": 100, "height": 500, "width": 640, "tabOrder": 100},
        "visual": {
            "visualType": "htmlContent443BE3AD55E043BF878BED274D3A6855",
            "query": {"queryState": {"content": {"projections": [{
                "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": "HTML_Portada_Hero"}},
                "queryRef": "_Medidas.HTML_Portada_Hero",
                "nativeQueryRef": "HTML_Portada_Hero",
                "active": True,
            }]}}},
            "objects": {
                "compatibility": [{"properties": {"legacyRendering": {"expr": {"Literal": {"Value": "true"}}}}}],
                "general": [{"properties": {}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
        },
    }, open(os.path.join(v_hero, "visual.json"), "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

    json.dump({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.5.0/schema.json",
        "name": "v_portada_btn",
        "position": {"x": 56, "y": 574, "z": 200, "height": 54, "width": 270, "tabOrder": 200},
        "visual": {
            "visualType": "actionButton",
            "objects": {
                "text": [
                    {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": "'🚀  EXPLORAR DASHBOARD'"}}}, "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}}, "bold": {"expr": {"Literal": {"Value": "true"}}}, "fontSize": {"expr": {"Literal": {"Value": "12D"}}}}, "selector": {"id": "default"}},
                ],
                "fill": [
                    {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#E50914'"}}}}}}, "selector": {"id": "default"}},
                    {"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#B91C1C'"}}}}}}, "selector": {"id": "hover"}},
                ],
                "outline": [
                    {"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}, "selector": {"id": "default"}},
                ],
                "shape": [{"properties": {"roundEdge": {"expr": {"Literal": {"Value": "10D"}}}}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "visualLink": [{
                    "properties": {
                        "show": {"expr": {"Literal": {"Value": "true"}}},
                        "type": {"expr": {"Literal": {"Value": "'PageNavigation'"}}},
                        "navigationSection": {"expr": {"Literal": {"Value": "'p1_resumen'"}}},
                    }
                }],
            },
        },
    }, open(os.path.join(v_btn, "visual.json"), "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

    # 5. Poner p0_portada como primera página y página activa en pages.json
    pj_path = os.path.join(PAGES_DIR, "pages.json")
    pj = json.load(open(pj_path, encoding="utf-8"))
    order = [p for p in pj["pageOrder"] if p != "p0_portada"]
    pj["pageOrder"] = ["p0_portada"] + order
    pj["activePageName"] = "p0_portada"
    json.dump(pj, open(pj_path, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

    print("Portada p0_portada creada y configurada como página inicial con éxito.")


if __name__ == "__main__":
    main()
