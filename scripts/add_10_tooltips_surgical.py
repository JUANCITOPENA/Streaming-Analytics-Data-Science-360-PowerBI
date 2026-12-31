"""
Inyector Quirúrgico de 10 Tooltips HTML/SVG Panorámicos (Portadas HD, Fotos Elenco, KPIs y Gráficos SVG)
Preserva al 100% los cambios manuales del usuario en Streaming_Analytics_DS_PBI.pbip.
"""

import json
import os
import uuid

PBIP = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI\pbip"
MED_PATH = os.path.join(PBIP, "Streaming_Analytics_DS_PBI.SemanticModel", "definition", "tables", "_Medidas.tmdl")
PAGES_DIR = os.path.join(PBIP, "Streaming_Analytics_DS_PBI.Report", "definition", "pages")


def uid() -> str:
    return str(uuid.uuid4())


def top3_posters_var(accent: str) -> str:
    return f"""\t\t\tVAR Top3 =
\t\t\t    CONCATENATEX(
\t\t\t        TOPN(3, FILTER(Fact_TMDB_Enriquecido, Fact_TMDB_Enriquecido[poster_url] <> ""), Fact_TMDB_Enriquecido[popularity], DESC, Fact_TMDB_Enriquecido[tmdb_rating], DESC, Fact_TMDB_Enriquecido[show_id], ASC),
\t\t\t        "<div style='background:#0F172A;border:1px solid #1E293B;border-radius:12px;padding:10px;display:flex;flex-direction:column;align-items:center;text-align:center;'>" &
\t\t\t        "<img src='" & Fact_TMDB_Enriquecido[poster_url] & "' style='width:142px;height:210px;border-radius:8px;object-fit:cover;border:2px solid {accent};margin-bottom:8px;box-shadow:0 8px 20px rgba(0,0,0,0.65);'/>" &
\t\t\t        "<div style='font-size:12.5px;font-weight:800;color:#F8FAFC;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;width:100%;'>" & Fact_TMDB_Enriquecido[title] & "</div>" &
\t\t\t        "<div style='font-size:11px;color:#F59E0B;font-weight:700;margin-top:3px;'>★ " & FORMAT(Fact_TMDB_Enriquecido[tmdb_rating], "0.0") & " · " & Fact_TMDB_Enriquecido[release_year] & "</div></div>",
\t\t\t        "",
\t\t\t        Fact_TMDB_Enriquecido[popularity], DESC
\t\t\t    )"""


def make_group_tt_measure(mname: str, badge: str, title_expr: str, accent: str) -> str:
    return f"""
\tmeasure '{mname}' =
\t\t\tVAR vTitle = {title_expr}
\t\t\tVAR vTot = COALESCE([Total Títulos], 0)
\t\t\tVAR vMov = COALESCE([Total Películas], 0)
\t\t\tVAR vPctM = INT(ROUND(COALESCE([% Películas], 0) * 100, 0))
\t\t\tVAR vRat = FORMAT(COALESCE([Rating TMDb Promedio], 0), "0.00")
\t\t\tVAR vRev = "$" & FORMAT(COALESCE([Taquilla Total USD], 0) / 1000000, "#,##0.0") & "M"
{top3_posters_var(accent)}
\t\t\tRETURN
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#0B0F19;border:2px solid {accent};border-radius:14px;padding:14px 16px;font-family:Segoe UI,sans-serif;color:#F8FAFC;display:flex;flex-direction:column;justify-content:space-between;overflow:hidden;'>" &
\t\t\t"<div style='display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1E293B;padding-bottom:8px;'>" &
\t\t\t"<div><div style='font-size:10px;color:{accent};font-weight:800;letter-spacing:1px;text-transform:uppercase;'>{badge}</div>" &
\t\t\t"<div style='font-size:19px;font-weight:900;color:#F8FAFC;'>" & vTitle & "</div></div>" &
\t\t\t"<div style='display:flex;gap:8px;'>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-radius:8px;padding:6px 10px;text-align:center;'><div style='font-size:9px;color:#94A3B8;'>TÍTULOS</div><div style='font-size:15px;font-weight:800;color:#F8FAFC;'>" & FORMAT(vTot, "#,##0") & "</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-radius:8px;padding:6px 10px;text-align:center;'><div style='font-size:9px;color:#94A3B8;'>RATING</div><div style='font-size:15px;font-weight:800;color:#F59E0B;'>★ " & vRat & "</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-radius:8px;padding:6px 10px;text-align:center;'><div style='font-size:9px;color:#94A3B8;'>TAQUILLA</div><div style='font-size:15px;font-weight:800;color:#10B981;'>" & vRev & "</div></div></div></div>" &
\t\t\t"<div style='margin:6px 0;'><div style='display:flex;justify-content:space-between;font-size:10px;color:#94A3B8;margin-bottom:3px;'><span>Mix Películas: <strong style='color:#38BDF8;'>" & vPctM & "%</strong> (" & FORMAT(vMov, "#,##0") & ")</span><span>Series: <strong style='color:#A855F7;'>" & (100 - vPctM) & "%</strong></span></div>" &
\t\t\t"<div style='width:100%;height:8px;background:#A855F7;border-radius:4px;overflow:hidden;'><div style='width:" & vPctM & "%;height:100%;background:linear-gradient(90deg,{accent},#38BDF8);'></div></div></div>" &
\t\t\t"<div style='display:grid;grid-template-columns:repeat(3,1fr);gap:10px;flex:1;align-items:center;'>" & Top3 & "</div></div>"
\t\tdisplayFolder: 07. Tooltips HTML
\t\tlineageTag: {uid()}
"""


def make_single_movie_tt_measure(mname: str, badge: str, accent: str) -> str:
    return f"""
\tmeasure '{mname}' =
\t\t\tVAR Sid = COALESCE(SELECTEDVALUE(Fact_Titulos[show_id]), SELECTEDVALUE(Fact_TMDB_Enriquecido[show_id]), MAXX(TOPN(1, Fact_TMDB_Enriquecido, Fact_TMDB_Enriquecido[popularity], DESC, Fact_TMDB_Enriquecido[tmdb_id], ASC), Fact_TMDB_Enriquecido[show_id]))
\t\t\tVAR vTitle = COALESCE(LOOKUPVALUE(Fact_Titulos[title], Fact_Titulos[show_id], Sid), "Título")
\t\t\tVAR vType = COALESCE(LOOKUPVALUE(Fact_Titulos[type], Fact_Titulos[show_id], Sid), "Movie")
\t\t\tVAR vYear = FORMAT(COALESCE(LOOKUPVALUE(Fact_Titulos[release_year], Fact_Titulos[show_id], Sid), 0), "0")
\t\t\tVAR vDur = COALESCE(LOOKUPVALUE(Fact_Titulos[duration_raw], Fact_Titulos[show_id], Sid), "-")
\t\t\tVAR vDesc = COALESCE(LOOKUPVALUE(Fact_Titulos[description], Fact_Titulos[show_id], Sid), "")
\t\t\tVAR vPoster = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[poster_url], Fact_TMDB_Enriquecido[show_id], Sid), "")
\t\t\tVAR vRat = FORMAT(COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[tmdb_rating], Fact_TMDB_Enriquecido[show_id], Sid), 0), "0.0")
\t\t\tVAR vVotes = FORMAT(COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[tmdb_votes], Fact_TMDB_Enriquecido[show_id], Sid), 0), "#,##0")
\t\t\tVAR vBud = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[budget_usd], Fact_TMDB_Enriquecido[show_id], Sid), 0)
\t\t\tVAR vRev = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[revenue_usd], Fact_TMDB_Enriquecido[show_id], Sid), 0)
\t\t\tVAR vProd = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[production_company], Fact_TMDB_Enriquecido[show_id], Sid), "Netflix")
\t\t\tVAR vCast =
\t\t\t    CONCATENATEX(
\t\t\t        TOPN(4, FILTER(ALL(Dim_Talento_TMDB), Dim_Talento_TMDB[show_id] = Sid && Dim_Talento_TMDB[profile_url] <> ""), Dim_Talento_TMDB[billing_order], ASC, Dim_Talento_TMDB[person_id], ASC, Dim_Talento_TMDB[character_or_job], ASC),
\t\t\t        "<div style='display:flex;flex-direction:column;align-items:center;text-align:center;background:#0F172A;border:1px solid #1E293B;border-radius:8px;padding:6px 4px;'>" &
\t\t\t        "<img src='" & Dim_Talento_TMDB[profile_url] & "' style='width:68px;height:68px;border-radius:50%;object-fit:cover;border:2px solid #38BDF8;margin-bottom:6px;'/>" &
\t\t\t        "<div style='font-size:11px;font-weight:700;color:#F8FAFC;line-height:1.15;'>" & Dim_Talento_TMDB[person_name] & "</div>" &
\t\t\t        "<div style='font-size:9.5px;color:#38BDF8;margin-top:2px;'>" & Dim_Talento_TMDB[role_type] & "</div></div>",
\t\t\t        "",
\t\t\t        Dim_Talento_TMDB[billing_order], ASC
\t\t\t    )
\t\t\tRETURN
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#0B0F19;border:2px solid {accent};border-radius:14px;padding:14px 16px;font-family:Segoe UI,sans-serif;color:#F8FAFC;display:flex;gap:16px;overflow:hidden;'>" &
\t\t\tIF(vPoster <> "", "<img src='" & vPoster & "' style='width:225px;height:335px;border-radius:12px;object-fit:cover;border:2.5px solid {accent};box-shadow:0 12px 30px rgba(0,0,0,0.75);flex-shrink:0;align-self:center;'/>", "<div style='width:225px;height:335px;border-radius:12px;background:#111827;border:2px dashed {accent};display:flex;align-items:center;justify-content:center;color:#94A3B8;font-size:13px;flex-shrink:0;align-self:center;'>Sin Portada</div>") &
\t\t\t"<div style='flex:1;min-width:0;display:flex;flex-direction:column;justify-content:space-between;'>" &
\t\t\t"<div><div style='font-size:11px;color:{accent};font-weight:800;letter-spacing:1px;text-transform:uppercase;'>{badge}</div>" &
\t\t\t"<div style='font-size:23px;font-weight:900;color:#F8FAFC;line-height:1.15;margin:4px 0;'>" & vTitle & "</div>" &
\t\t\t"<div style='font-size:12px;color:#38BDF8;font-weight:600;'>" & vType & " · " & vYear & " · " & vDur & " · " & vProd & "</div>" &
\t\t\t"<div style='font-size:12.5px;color:#CBD5E1;line-height:1.45;margin-top:8px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;'>" & vDesc & "</div></div>" &
\t\t\t"<div style='display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:10px 0;'>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:2.5px solid #F59E0B;border-radius:10px;padding:8px;text-align:center;'><div style='font-size:10px;color:#94A3B8;font-weight:700;'>RATING TMDb</div><div style='font-size:18px;font-weight:800;color:#F59E0B;'>★ " & vRat & "</div><div style='font-size:9.5px;color:#64748B;'>" & vVotes & " votos</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:2.5px solid #38BDF8;border-radius:10px;padding:8px;text-align:center;'><div style='font-size:10px;color:#94A3B8;font-weight:700;'>PRESUPUESTO</div><div style='font-size:17px;font-weight:800;color:#F8FAFC;'>" & IF(vBud > 0, "$" & FORMAT(vBud / 1000000, "#,##0.0") & "M", vDur) & "</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:2.5px solid #10B981;border-radius:10px;padding:8px;text-align:center;'><div style='font-size:10px;color:#94A3B8;font-weight:700;'>TAQUILLA</div><div style='font-size:17px;font-weight:800;color:#10B981;'>" & IF(vRev > 0, "$" & FORMAT(vRev / 1000000, "#,##0.0") & "M", "Streaming") & "</div></div></div>" &
\t\t\t"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:8px;'>" & vCast & "</div></div></div>"
\t\tdisplayFolder: 07. Tooltips HTML
\t\tlineageTag: {uid()}
"""


def main():
    # 1. Reemplazar 10 medidas HTML_TT_01..10 en _Medidas.tmdl (siempre actualizado)
    med_txt = open(MED_PATH, "r", encoding="utf-8").read()
    idx_tt = med_txt.find("\tmeasure 'HTML_TT_01'")
    if idx_tt == -1:
        idx_tt = med_txt.find("\tmeasure HTML_TT_01")
    idx_dum = med_txt.find("\tcolumn Dummy")
    if idx_tt != -1 and idx_dum != -1:
        med_txt = med_txt[:idx_tt] + med_txt[idx_dum:]
    tt_measures = (
            make_group_tt_measure("HTML_TT_01", "EVOLUCIÓN ANUAL · TOP 3 PORTADAS", 'COALESCE("Año " & FORMAT(SELECTEDVALUE(Dim_Calendario[year]), "0"), "Catálogo Histórico")', "#E50914") +
            make_group_tt_measure("HTML_TT_02", "RADIOGRAFÍA DE GÉNERO · TOP 3", 'COALESCE(SELECTEDVALUE(Bridge_Genero[genre]), "Todos los Géneros")', "#38BDF8") +
            make_group_tt_measure("HTML_TT_03", "SEGMENTO DE AUDIENCIA · TOP 3", 'COALESCE(SELECTEDVALUE(Fact_Titulos[audience_segment]), "Todas las Audiencias")', "#F59E0B") +
            make_group_tt_measure("HTML_TT_04", "PAÍS PRODUCTOR · TOP 3 PORTADAS", 'COALESCE(SELECTEDVALUE(Bridge_Pais[country]), "Producción Global")', "#10B981") +
            make_group_tt_measure("HTML_TT_05", "CLUSTER SEMÁNTICO NLP · TOP 3", 'COALESCE(SELECTEDVALUE(Dim_Clusters[cluster_name]), "Clusters NLP")', "#A855F7") +
            make_group_tt_measure("HTML_TT_06", "TONO DE SINOPSIS · TOP 3", 'COALESCE(SELECTEDVALUE(Fact_Titulos[tone_label]), "Tono NLP")', "#EC4899") +
            make_group_tt_measure("HTML_TT_07", "PRODUCTORA BOX OFFICE · TOP 3", 'COALESCE(SELECTEDVALUE(Fact_TMDB_Enriquecido[production_company]), "Productoras")', "#10B981") +
            make_single_movie_tt_measure("HTML_TT_08", "FICHA BOX OFFICE & ELENCO HD", "#10B981") +
            make_single_movie_tt_measure("HTML_TT_09", "VISTA RÁPIDA DE TÍTULO · PORTADA & ELENCO HD", "#E50914") +
        make_group_tt_measure("HTML_TT_10", "ESTRENOS DEL AÑO · TOP 3 PORTADAS", 'COALESCE("Estrenos " & FORMAT(SELECTEDVALUE(Fact_Titulos[release_year]), "0"), "Estrenos")', "#F59E0B")
    )
    med_txt = med_txt.replace("\tcolumn Dummy", tt_measures + "\n\tcolumn Dummy")
    with open(MED_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(med_txt)
    print("10 medidas HTML_TT_01..10 actualizadas en _Medidas.tmdl")

    # 2. Crear las 10 páginas de Tooltip en formato panorámico anti-recorte
    tt_pages = [
        ("tt_01_evolucion", "TT_01_Evolucion", "HTML_TT_01", 780, 500),
        ("tt_02_genero", "TT_02_Genero", "HTML_TT_02", 780, 500),
        ("tt_03_audiencia", "TT_03_Audiencia", "HTML_TT_03", 780, 500),
        ("tt_04_pais", "TT_04_Pais", "HTML_TT_04", 780, 500),
        ("tt_05_cluster", "TT_05_Cluster", "HTML_TT_05", 780, 500),
        ("tt_06_tono", "TT_06_Tono", "HTML_TT_06", 780, 500),
        ("tt_07_productora", "TT_07_Productora", "HTML_TT_07", 780, 500),
        ("tt_08_boxoffice", "TT_08_BoxOffice", "HTML_TT_08", 860, 520),
        ("tt_09_ficha", "TT_09_Ficha", "HTML_TT_09", 860, 520),
        ("tt_10_estrenos", "TT_10_Estrenos", "HTML_TT_10", 780, 500),
    ]

    pages_json_path = os.path.join(PAGES_DIR, "pages.json")
    pj = json.load(open(pages_json_path, encoding="utf-8"))

    for pid, dname, mname, w, h in tt_pages:
        pdir = os.path.join(PAGES_DIR, pid)
        vdir = os.path.join(pdir, "visuals", f"v_{pid}")
        os.makedirs(vdir, exist_ok=True)

        json.dump({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
            "name": pid,
            "displayName": dname,
            "displayOption": "ActualSize",
            "height": h,
            "width": w,
            "type": "Tooltip",
            "visibility": "HiddenInViewMode",
        }, open(os.path.join(pdir, "page.json"), "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

        json.dump({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.5.0/schema.json",
            "name": f"v_{pid}",
            "position": {"x": 0, "y": 0, "z": 100, "height": h, "width": w, "tabOrder": 100},
            "visual": {
                "visualType": "htmlContent443BE3AD55E043BF878BED274D3A6855",
                "query": {"queryState": {"content": {"projections": [{
                    "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": mname}},
                    "queryRef": f"_Medidas.{mname}",
                    "nativeQueryRef": mname,
                    "active": True,
                }]}}},
                "objects": {
                    "compatibility": [{"properties": {"legacyRendering": {"expr": {"Literal": {"Value": "true"}}}}}],
                    "general": [{"properties": {}}],
                },
                "visualContainerObjects": {
                    "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                    "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                },
            },
        }, open(os.path.join(vdir, "visual.json"), "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

        if pid not in pj["pageOrder"]:
            pj["pageOrder"].append(pid)

    json.dump(pj, open(pages_json_path, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)

    # 3. Vincular cada visual nativo a su página Tooltip
    bindings = {
        ("p1_resumen", "v_trend"): "tt_01_evolucion",
        ("p1_resumen", "v_genre"): "tt_02_genero",
        ("p1_resumen", "v_aud"): "tt_03_audiencia",
        ("p1_resumen", "v_country"): "tt_04_pais",
        ("p2_ciencia_datos", "v_scatter"): "tt_05_cluster",
        ("p2_ciencia_datos", "v_tone"): "tt_06_tono",
        ("p3_recomendador", "v_table_cat"): "tt_09_ficha",
        ("p4_finanzas_tmdb", "v_prod_rev"): "tt_07_productora",
        ("p4_finanzas_tmdb", "v_bud_rev"): "tt_08_boxoffice",
        ("p5_elenco_fotos", "v_table_tmdb"): "tt_09_ficha",
        ("p6_navidad", "v_tbl_p6"): "tt_09_ficha",
        ("p6_navidad", "v_trend_p6"): "tt_10_estrenos",
        ("p7_terror", "v_tbl_p7"): "tt_09_ficha",
        ("p7_terror", "v_trend_p7"): "tt_10_estrenos",
        ("p8_ia_tech", "v_tbl_p8"): "tt_09_ficha",
        ("p8_ia_tech", "v_trend_p8"): "tt_10_estrenos",
        ("p9_animadas", "v_tbl_p9"): "tt_09_ficha",
        ("p9_animadas", "v_trend_p9"): "tt_10_estrenos",
    }

    linked = 0
    for (page, vid), tt_pid in bindings.items():
        vp = os.path.join(PAGES_DIR, page, "visuals", vid, "visual.json")
        if not os.path.exists(vp):
            continue
        d = json.load(open(vp, encoding="utf-8"))
        vco = d.setdefault("visual", {}).setdefault("visualContainerObjects", {})
        vco.pop("tooltips", None)
        vco["visualTooltip"] = [{
            "properties": {
                "show": {"expr": {"Literal": {"Value": "true"}}},
                "type": {"expr": {"Literal": {"Value": "'Canvas'"}}},
                "section": {"expr": {"Literal": {"Value": f"'{tt_pid}'"}}},
            }
        }]
        json.dump(d, open(vp, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)
        linked += 1

    print(f"10 páginas Tooltip creadas y {linked} visuales nativos vinculados con éxito.")


if __name__ == "__main__":
    main()
