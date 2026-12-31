"""
Generador Autónomo de Proyecto Power BI (PBIP / PBIR / TMDL) — Zero-Frown Gate JPV
Proyecto: Streaming_Analytics_DS_PBI (Netflix 8,807 títulos + ML/NLP + DAX + HTML/SVG)
"""

import json
import os
import re
import shutil
import uuid

BASE_DIR = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\Streaming_Analytics_DS_PBI"
DATA_DIR = os.path.join(BASE_DIR, "data", "model_star")
PBIP_ROOT = os.path.join(BASE_DIR, "pbip")
PROJ_NAME = "Streaming_Analytics_DS_PBI"

SM_DIR = os.path.join(PBIP_ROOT, f"{PROJ_NAME}.SemanticModel")
RP_DIR = os.path.join(PBIP_ROOT, f"{PROJ_NAME}.Report")


def uid() -> str:
    return str(uuid.uuid4())


def write_text(path: str, content: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def write_json(path: str, obj: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def csv_table_tmdl(table_name: str, csv_file: str, columns: list[tuple[str, str, str | None]]) -> str:
    """
    Genera archivo .tmdl 100% compatible con TmdlParser (TABs estrictos, partition nivel 1).
    columns: lista de (col_name, dataType, formatString_or_None)
    """
    lines = [
        f"table {table_name}",
        f"\tlineageTag: {uid()}",
        "",
    ]
    m_types = []
    for col, dtype, fmt in columns:
        lines.append(f"\tcolumn {col}")
        lines.append(f"\t\tdataType: {dtype}")
        if fmt:
            lines.append(f"\t\tformatString: {fmt}")
        lines.append(f"\t\tlineageTag: {uid()}")
        lines.append("\t\tsummarizeBy: none")
        lines.append(f"\t\tsourceColumn: {col}")
        lines.append("")
        m_type = {
            "string": "type text",
            "int64": "Int64.Type",
            "double": "type number",
            "dateTime": "type date",
            "boolean": "type logical",
        }[dtype]
        m_types.append(f'{{"{col}", {m_type}}}')

    m_type_list = ", ".join(m_types)
    lines.extend([
        f"\tpartition {table_name} = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\tlet",
        f'\t\t\t    Origen = Csv.Document(File.Contents(RutaDatos & "\\{csv_file}"), [Delimiter=",", Columns={len(columns)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '\t\t\t    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars=true]),',
        f"\t\t\t    Tipos = Table.TransformColumnTypes(Encabezados, {{{m_type_list}}}, \"en-US\")",
        "\t\t\tin",
        "\t\t\t    Tipos",
        "",
    ])
    return "\n".join(lines)


def build_semantic_model():
    def_dir = os.path.join(SM_DIR, "definition")
    tables_dir = os.path.join(def_dir, "tables")

    write_json(os.path.join(SM_DIR, ".platform"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": PROJ_NAME},
        "config": {"version": "2.0", "logicalId": uid()},
    })

    write_json(os.path.join(SM_DIR, "definition.pbism"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2",
        "settings": {},
    })

    write_text(os.path.join(def_dir, "database.tmdl"), "database\n\tcompatibilityLevel: 1567\n")

    write_text(os.path.join(def_dir, "model.tmdl"), "\n".join([
        "model Model",
        "\tculture: es-ES",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: es-DO",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        "ref table Fact_Titulos",
        "ref table Dim_Calendario",
        "ref table Dim_Clusters",
        "ref table Bridge_Genero",
        "ref table Bridge_Pais",
        "ref table Bridge_Director",
        "ref table Bridge_Elenco",
        "ref table Fact_Recomendaciones",
        "ref table Fact_TMDB_Enriquecido",
        "ref table Dim_Talento_TMDB",
        "ref table Dim_Perfiles",
        "ref table _Medidas",
        "",
    ]))

    write_text(os.path.join(def_dir, "expressions.tmdl"), "\n".join([
        "expression RutaDatos =",
        f'\t\t"{DATA_DIR}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
        f"\tlineageTag: {uid()}",
        "",
    ]))

    # Tablas del Modelo Estrella
    tables_spec = {
        "Fact_Titulos": ("Fact_Titulos.csv", [
            ("show_id", "string", None),
            ("type", "string", None),
            ("title", "string", None),
            ("release_year", "int64", "0"),
            ("date_added", "dateTime", "Short Date"),
            ("year_added", "int64", "0"),
            ("month_added", "int64", "0"),
            ("acquisition_lag_years", "int64", "0"),
            ("is_same_year_release", "boolean", None),
            ("rating", "string", None),
            ("audience_segment", "string", None),
            ("duration_raw", "string", None),
            ("duration_minutes", "double", "#,##0.0"),
            ("seasons_count", "double", "#,##0.0"),
            ("primary_country", "string", None),
            ("primary_genre", "string", None),
            ("genre_count", "int64", "0"),
            ("country_count", "int64", "0"),
            ("director_count", "int64", "0"),
            ("cast_count", "int64", "0"),
            ("cluster_id", "int64", "0"),
            ("cluster_name", "string", None),
            ("svd_x", "double", "0.0000"),
            ("svd_y", "double", "0.0000"),
            ("sentiment_polarity", "double", "0.00"),
            ("tone_label", "string", None),
            ("description", "string", None),
            ("tiene_tmdb", "string", None),
            ("tiene_taquilla", "string", None),
            ("es_navidad", "string", None),
            ("es_terror", "string", None),
            ("es_ia_tech", "string", None),
            ("es_animada_ninos", "string", None),
        ]),
        "Dim_Calendario": ("Dim_Calendario.csv", [
            ("date", "dateTime", "Short Date"),
            ("year", "int64", "0"),
            ("quarter", "string", None),
            ("month_num", "int64", "0"),
            ("month_name", "string", None),
            ("year_month", "string", None),
            ("day_of_week", "string", None),
        ]),
        "Dim_Clusters": ("Dim_Clusters.csv", [
            ("cluster_id", "int64", "0"),
            ("cluster_name", "string", None),
            ("top_keywords", "string", None),
            ("titles_count", "int64", "#,##0"),
        ]),
        "Bridge_Genero": ("Bridge_Genero.csv", [
            ("show_id", "string", None),
            ("genre", "string", None),
        ]),
        "Bridge_Pais": ("Bridge_Pais.csv", [
            ("show_id", "string", None),
            ("country", "string", None),
        ]),
        "Bridge_Director": ("Bridge_Director.csv", [
            ("show_id", "string", None),
            ("director", "string", None),
        ]),
        "Bridge_Elenco": ("Bridge_Elenco.csv", [
            ("show_id", "string", None),
            ("actor", "string", None),
        ]),
        "Fact_Recomendaciones": ("Fact_Recomendaciones.csv", [
            ("show_id", "string", None),
            ("rec_rank", "int64", "0"),
            ("rec_show_id", "string", None),
            ("rec_title", "string", None),
            ("rec_type", "string", None),
            ("rec_release_year", "int64", "0"),
            ("rec_rating", "string", None),
            ("rec_primary_genre", "string", None),
            ("similarity_score", "double", "0.0%"),
        ]),
        "Fact_TMDB_Enriquecido": ("Fact_TMDB_Enriquecido.csv", [
            ("show_id", "string", None),
            ("tmdb_id", "int64", "0"),
            ("title", "string", None),
            ("type", "string", None),
            ("release_year", "int64", "0"),
            ("poster_url", "string", None),
            ("backdrop_url", "string", None),
            ("budget_usd", "int64", "$#,##0"),
            ("revenue_usd", "int64", "$#,##0"),
            ("profit_usd", "int64", "$#,##0"),
            ("roi_ratio", "double", "0.0%"),
            ("tmdb_rating", "double", "0.0"),
            ("tmdb_votes", "int64", "#,##0"),
            ("popularity", "double", "#,##0.0"),
            ("original_language", "string", None),
            ("production_company", "string", None),
            ("tagline", "string", None),
        ]),
        "Dim_Talento_TMDB": ("Dim_Talento_TMDB.csv", [
            ("show_id", "string", None),
            ("tmdb_id", "int64", "0"),
            ("title", "string", None),
            ("person_id", "int64", "0"),
            ("person_name", "string", None),
            ("role_type", "string", None),
            ("character_or_job", "string", None),
            ("profile_url", "string", None),
            ("popularity", "double", "#,##0.0"),
            ("billing_order", "int64", "0"),
        ]),
        "Dim_Perfiles": ("Dim_Perfiles.csv", [
            ("perfil_id", "int64", "0"),
            ("nombre", "string", None),
            ("tipo", "string", None),
            ("avatar_url", "string", None),
        ]),
    }

    # Limpiar tablas LocalDateTable huérfanas si existen
    if os.path.isdir(tables_dir):
        for fn in os.listdir(tables_dir):
            if fn.startswith(("LocalDateTable_", "DateTableTemplate_")):
                os.remove(os.path.join(tables_dir, fn))

    for tname, (csv_f, cols) in tables_spec.items():
        write_text(os.path.join(tables_dir, f"{tname}.tmdl"), csv_table_tmdl(tname, csv_f, cols))

    # Tabla _Medidas (DAX Nativo + HTML/SVG)
    medidas_tmdl = f"""table _Medidas
\tlineageTag: {uid()}

\tmeasure 'Total Títulos' =
\t\t\tCOALESCE(DISTINCTCOUNT(Fact_Titulos[show_id]), 0)
\t\tformatString: #,##0
\t\tdisplayFolder: 01. KPIs Catálogo
\t\tlineageTag: {uid()}

\tmeasure 'Total Películas' =
\t\t\tCOALESCE(CALCULATE(DISTINCTCOUNT(Fact_Titulos[show_id]), Fact_Titulos[type] = "Movie"), 0)
\t\tformatString: #,##0
\t\tdisplayFolder: 01. KPIs Catálogo
\t\tlineageTag: {uid()}

\tmeasure 'Total Series' =
\t\t\tCOALESCE(CALCULATE(DISTINCTCOUNT(Fact_Titulos[show_id]), Fact_Titulos[type] = "TV Show"), 0)
\t\tformatString: #,##0
\t\tdisplayFolder: 01. KPIs Catálogo
\t\tlineageTag: {uid()}

\tmeasure '% Películas' =
\t\t\tCOALESCE(DIVIDE([Total Películas], [Total Títulos], 0), 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: 01. KPIs Catálogo
\t\tlineageTag: {uid()}

\tmeasure '% Series' =
\t\t\tCOALESCE(DIVIDE([Total Series], [Total Títulos], 0), 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: 01. KPIs Catálogo
\t\tlineageTag: {uid()}

\tmeasure 'Duración Promedio Min' =
\t\t\tCOALESCE(AVERAGE(Fact_Titulos[duration_minutes]), 0)
\t\tformatString: #,##0.0
\t\tdisplayFolder: 02. Contenido y Adquisición
\t\tlineageTag: {uid()}

\tmeasure 'Temporadas Promedio' =
\t\t\tCOALESCE(AVERAGE(Fact_Titulos[seasons_count]), 0)
\t\tformatString: 0.00
\t\tdisplayFolder: 02. Contenido y Adquisición
\t\tlineageTag: {uid()}

\tmeasure 'Lag Adquisición Promedio' =
\t\t\tCOALESCE(AVERAGE(Fact_Titulos[acquisition_lag_years]), 0)
\t\tformatString: 0.00
\t\tdisplayFolder: 02. Contenido y Adquisición
\t\tlineageTag: {uid()}

\tmeasure '% Estrenos Mismo Año' =
\t\t\tCOALESCE(DIVIDE(CALCULATE(DISTINCTCOUNT(Fact_Titulos[show_id]), Fact_Titulos[is_same_year_release] = TRUE()), [Total Títulos], 0), 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: 02. Contenido y Adquisición
\t\tlineageTag: {uid()}

\tmeasure 'Títulos Año Anterior' =
\t\t\tCOALESCE(CALCULATE([Total Títulos], SAMEPERIODLASTYEAR(Dim_Calendario[date])), 0)
\t\tformatString: #,##0
\t\tdisplayFolder: 02. Contenido y Adquisición
\t\tlineageTag: {uid()}

\tmeasure 'Crecimiento YoY %' =
\t\t\tVAR Actual = [Total Títulos]
\t\t\tVAR Anterior = [Títulos Año Anterior]
\t\t\tRETURN COALESCE(DIVIDE(Actual - Anterior, Anterior, 0), 0)
\t\tformatString: +0.0%;-0.0%;0.0%
\t\tdisplayFolder: 02. Contenido y Adquisición
\t\tlineageTag: {uid()}

\tmeasure 'Países Activos' =
\t\t\tCOALESCE(DISTINCTCOUNT(Bridge_Pais[country]), 0)
\t\tformatString: #,##0
\t\tdisplayFolder: 01. KPIs Catálogo
\t\tlineageTag: {uid()}

\tmeasure 'Similitud Top1 Promedio' =
\t\t\tCOALESCE(CALCULATE(AVERAGE(Fact_Recomendaciones[similarity_score]), Fact_Recomendaciones[rec_rank] = 1), 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: 03. Ciencia de Datos ML
\t\tlineageTag: {uid()}

\tmeasure 'SVD X Promedio' =
\t\t\tCOALESCE(AVERAGE(Fact_Titulos[svd_x]), 0)
\t\tformatString: 0.000
\t\tdisplayFolder: 03. Ciencia de Datos ML
\t\tlineageTag: {uid()}

\tmeasure 'SVD Y Promedio' =
\t\t\tCOALESCE(AVERAGE(Fact_Titulos[svd_y]), 0)
\t\tformatString: 0.000
\t\tdisplayFolder: 03. Ciencia de Datos ML
\t\tlineageTag: {uid()}

\tmeasure 'Presupuesto Total USD' =
\t\t\tCOALESCE(SUM(Fact_TMDB_Enriquecido[budget_usd]), 0)
\t\tformatString: $#,##0
\t\tdisplayFolder: 05. Finanzas TMDb
\t\tlineageTag: {uid()}

\tmeasure 'Taquilla Total USD' =
\t\t\tCOALESCE(SUM(Fact_TMDB_Enriquecido[revenue_usd]), 0)
\t\tformatString: $#,##0
\t\tdisplayFolder: 05. Finanzas TMDb
\t\tlineageTag: {uid()}

\tmeasure 'Utilidad Neta USD' =
\t\t\tCOALESCE(SUM(Fact_TMDB_Enriquecido[profit_usd]), 0)
\t\tformatString: $#,##0
\t\tdisplayFolder: 05. Finanzas TMDb
\t\tlineageTag: {uid()}

\tmeasure 'ROI Promedio %' =
\t\t\tCOALESCE(DIVIDE([Utilidad Neta USD], [Presupuesto Total USD], 0), 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: 05. Finanzas TMDb
\t\tlineageTag: {uid()}

\tmeasure 'Rating TMDb Promedio' =
\t\t\tCOALESCE(CALCULATE(AVERAGE(Fact_TMDB_Enriquecido[tmdb_rating]), Fact_TMDB_Enriquecido[tmdb_rating] > 0), 0)
\t\tformatString: 0.00
\t\tdisplayFolder: 05. Finanzas TMDb
\t\tlineageTag: {uid()}

\tmeasure 'HTML_Sidebar_Brand' =
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#0D1321;border-right:1px solid #1F2937;border-bottom:2px solid #E50914;display:flex;align-items:center;justify-content:center;gap:8px;font-family:Segoe UI,sans-serif;color:#F8FAFC;'>" &
\t\t\t"<div style='width:8px;height:26px;background:#E50914;border-radius:3px;'></div>" &
\t\t\t"<div><div style='font-size:13px;font-weight:900;letter-spacing:0.8px;line-height:1;'>STREAMING</div><div style='font-size:9px;color:#38BDF8;font-weight:700;letter-spacing:1.2px;'>DATA SCIENCE</div></div></div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}

\tmeasure 'HTML_Header_Ejecutivo' =
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:linear-gradient(90deg,#0B0F19 0%,#141B2D 65%,#2A0B10 100%);border-bottom:2px solid #E50914;display:flex;align-items:center;justify-content:space-between;padding:0 20px;font-family:Segoe UI,sans-serif;color:#F8FAFC;'>" &
\t\t\t"<div><div style='font-size:17px;font-weight:800;letter-spacing:0.5px;'>STREAMING ANALYTICS & DATA SCIENCE 360 · TMDb PRO</div>" &
\t\t\t"<div style='font-size:10.5px;color:#94A3B8;'>Catálogo Netflix (8,807 Títulos) · Finanzas TMDb ($4.0B Taquilla) · Clustering NLP · Elenco & Portadas HD</div></div>" &
\t\t\t"<div style='display:flex;align-items:center;gap:10px;'>" &
\t\t\t"<span style='background:#1F2937;border:1px solid #374151;padding:4px 12px;border-radius:20px;font-size:11px;color:#38BDF8;font-weight:600;'>Ing. Juancito Peña</span>" &
\t\t\t"<img src='https://avatars.githubusercontent.com/u/38921558?v=4' style='width:34px;height:34px;border-radius:50%;border:2px solid #E50914;object-fit:cover;' title='Ing. Juancito Peña'/></div></div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}

\tmeasure 'HTML_KPI_Finanzas_1x4' =
\t\t\tVAR vBud = "$" & FORMAT([Presupuesto Total USD] / 1000000, "#,##0.0") & "M"
\t\t\tVAR vRev = "$" & FORMAT([Taquilla Total USD] / 1000000, "#,##0.0") & "M"
\t\t\tVAR vProf = "$" & FORMAT([Utilidad Neta USD] / 1000000, "#,##0.0") & "M"
\t\t\tVAR vRoi = FORMAT([ROI Promedio %], "0.0%")
\t\t\tVAR vRat = FORMAT([Rating TMDb Promedio], "0.00") & " / 10"
\t\t\tRETURN
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:6px 4px;font-family:Segoe UI,sans-serif;background:transparent;'>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #F59E0B;border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;justify-content:space-between;'><div style='font-size:11px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>Presupuesto Total (TMDb)</div><div style='font-size:26px;font-weight:800;color:#F8FAFC;'>" & vBud & "</div><div style='font-size:11px;color:#F59E0B;'>Inversión de Producción USD</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #10B981;border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;justify-content:space-between;'><div style='font-size:11px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>Taquilla Global (Revenue)</div><div style='font-size:26px;font-weight:800;color:#10B981;'>" & vRev & "</div><div style='font-size:11px;color:#94A3B8;'>Recaudación Box Office USD</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #38BDF8;border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;justify-content:space-between;'><div style='font-size:11px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>Utilidad Neta & ROI</div><div style='font-size:26px;font-weight:800;color:#38BDF8;'>" & vProf & "</div><div style='font-size:11px;color:#34D399;'>ROI Agregado: " & vRoi & "</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #E50914;border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;justify-content:space-between;'><div style='font-size:11px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>Rating Promedio TMDb</div><div style='font-size:26px;font-weight:800;color:#F8FAFC;'>" & vRat & "</div><div style='font-size:11px;color:#E50914;'>Calificación Audiencia Global</div></div>" &
\t\t\t"</div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}

\tmeasure 'HTML_Top_Taquilla_Posters' =
\t\t\tVAR Cards =
\t\t\t    CONCATENATEX(
\t\t\t        TOPN(6, FILTER(Fact_TMDB_Enriquecido, Fact_TMDB_Enriquecido[revenue_usd] > 0 && Fact_TMDB_Enriquecido[poster_url] <> ""), Fact_TMDB_Enriquecido[revenue_usd], DESC, Fact_TMDB_Enriquecido[tmdb_id], ASC),
\t\t\t        "<div style='background:#0F172A;border:1px solid #1E293B;border-radius:10px;padding:8px;display:flex;gap:10px;align-items:center;'>" &
\t\t\t        "<img src='" & Fact_TMDB_Enriquecido[poster_url] & "' style='width:52px;height:76px;border-radius:6px;object-fit:cover;flex-shrink:0;'/>" &
\t\t\t        "<div style='min-width:0;flex:1;'>" &
\t\t\t        "<div style='font-size:12px;font-weight:800;color:#F8FAFC;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>" & Fact_TMDB_Enriquecido[title] & "</div>" &
\t\t\t        "<div style='font-size:10px;color:#94A3B8;margin:2px 0;'>" & Fact_TMDB_Enriquecido[release_year] & " · " & Fact_TMDB_Enriquecido[production_company] & "</div>" &
\t\t\t        "<div style='font-size:11px;color:#10B981;font-weight:700;'>Taquilla: $" & FORMAT(Fact_TMDB_Enriquecido[revenue_usd] / 1000000, "#,##0.0") & "M</div>" &
\t\t\t        "<div style='font-size:10px;color:#F59E0B;'>Presup: $" & FORMAT(Fact_TMDB_Enriquecido[budget_usd] / 1000000, "#,##0.0") & "M · ★ " & FORMAT(Fact_TMDB_Enriquecido[tmdb_rating], "0.0") & "</div></div></div>",
\t\t\t        "",
\t\t\t        Fact_TMDB_Enriquecido[revenue_usd], DESC
\t\t\t    )
\t\t\tRETURN
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#111827;border:1px solid #1F2937;border-radius:12px;padding:10px;font-family:Segoe UI,sans-serif;display:flex;flex-direction:column;overflow:hidden;'>" &
\t\t\t"<div style='font-size:11px;font-weight:800;color:#F8FAFC;margin-bottom:6px;border-left:3px solid #10B981;padding-left:8px;'>TOP 6 PELÍCULAS MÁS TAQUILLERAS (PORTADAS HD TMDb)</div>" &
\t\t\t"<div style='display:grid;grid-template-columns:repeat(2,1fr);grid-template-rows:repeat(3,1fr);gap:6px;flex:1;min-height:0;'>" & Cards & "</div></div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}

\tmeasure 'HTML_Ficha_Elenco_Fotos' =
\t\t\tVAR TargetShowId =
\t\t\t    IF(
\t\t\t        HASONEVALUE(Fact_TMDB_Enriquecido[show_id]),
\t\t\t        SELECTEDVALUE(Fact_TMDB_Enriquecido[show_id]),
\t\t\t        COALESCE(
\t\t\t            MAXX(
\t\t\t                TOPN(
\t\t\t                    1,
\t\t\t                    FILTER(Fact_TMDB_Enriquecido, Fact_TMDB_Enriquecido[type] = "Movie" && Fact_TMDB_Enriquecido[budget_usd] > 0 && Fact_TMDB_Enriquecido[revenue_usd] > 0 && Fact_TMDB_Enriquecido[poster_url] <> ""),
\t\t\t                    Fact_TMDB_Enriquecido[tmdb_rating], DESC,
\t\t\t                    Fact_TMDB_Enriquecido[tmdb_votes], DESC,
\t\t\t                    Fact_TMDB_Enriquecido[tmdb_id], ASC
\t\t\t                ),
\t\t\t                Fact_TMDB_Enriquecido[show_id]
\t\t\t            ),
\t\t\t            MAXX(
\t\t\t                TOPN(
\t\t\t                    1,
\t\t\t                    FILTER(Fact_TMDB_Enriquecido, Fact_TMDB_Enriquecido[poster_url] <> ""),
\t\t\t                    Fact_TMDB_Enriquecido[tmdb_rating], DESC,
\t\t\t                    Fact_TMDB_Enriquecido[tmdb_votes], DESC,
\t\t\t                    Fact_TMDB_Enriquecido[tmdb_id], ASC
\t\t\t                ),
\t\t\t                Fact_TMDB_Enriquecido[show_id]
\t\t\t            )
\t\t\t        )
\t\t\t    )
\t\t\tVAR TTitle = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[title], Fact_TMDB_Enriquecido[show_id], TargetShowId), "Sin título")
\t\t\tVAR TType = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[type], Fact_TMDB_Enriquecido[show_id], TargetShowId), "Movie")
\t\t\tVAR TPoster = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[poster_url], Fact_TMDB_Enriquecido[show_id], TargetShowId), "")
\t\t\tVAR TTagRaw = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[tagline], Fact_TMDB_Enriquecido[show_id], TargetShowId), "")
\t\t\tVAR TTag = IF(TTagRaw <> "", TTagRaw, COALESCE(LOOKUPVALUE(Fact_Titulos[description], Fact_Titulos[show_id], TargetShowId), "Ficha enriquecida TMDb."))
\t\t\tVAR TProd = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[production_company], Fact_TMDB_Enriquecido[show_id], TargetShowId), "Netflix / Independiente")
\t\t\tVAR TYear = FORMAT(COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[release_year], Fact_TMDB_Enriquecido[show_id], TargetShowId), 0), "0")
\t\t\tVAR TLang = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[original_language], Fact_TMDB_Enriquecido[show_id], TargetShowId), "EN")
\t\t\tVAR TRat = FORMAT(COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[tmdb_rating], Fact_TMDB_Enriquecido[show_id], TargetShowId), 0), "0.0")
\t\t\tVAR TVotes = FORMAT(COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[tmdb_votes], Fact_TMDB_Enriquecido[show_id], TargetShowId), 0), "#,##0")
\t\t\tVAR BudVal = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[budget_usd], Fact_TMDB_Enriquecido[show_id], TargetShowId), 0)
\t\t\tVAR RevVal = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[revenue_usd], Fact_TMDB_Enriquecido[show_id], TargetShowId), 0)
\t\t\tVAR RoiVal = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[roi_ratio], Fact_TMDB_Enriquecido[show_id], TargetShowId), 0)
\t\t\tVAR TPop = FORMAT(COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[popularity], Fact_TMDB_Enriquecido[show_id], TargetShowId), 0), "#,##0.0")
\t\t\tVAR TDur = COALESCE(LOOKUPVALUE(Fact_Titulos[duration_raw], Fact_Titulos[show_id], TargetShowId), "-")
\t\t\tVAR TAud = COALESCE(LOOKUPVALUE(Fact_Titulos[audience_segment], Fact_Titulos[show_id], TargetShowId), "General")
\t\t\tVAR TTone = COALESCE(LOOKUPVALUE(Fact_Titulos[tone_label], Fact_Titulos[show_id], TargetShowId), "Equilibrado")
\t\t\tVAR HasFin = (BudVal > 0 || RevVal > 0)
\t\t\tVAR Kpi2Lbl = IF(HasFin, "Presupuesto", "Duración / Formato")
\t\t\tVAR Kpi2Val = IF(HasFin, IF(BudVal > 0, "$" & FORMAT(BudVal / 1000000, "#,##0.0") & "M", "Original"), TDur)
\t\t\tVAR Kpi2Sub = IF(HasFin, "Producción USD", TType)
\t\t\tVAR Kpi3Lbl = IF(HasFin, "Taquilla", "Popularidad TMDb")
\t\t\tVAR Kpi3Val = IF(HasFin, IF(RevVal > 0, "$" & FORMAT(RevVal / 1000000, "#,##0.0") & "M", "Streaming"), TPop)
\t\t\tVAR Kpi3Sub = IF(HasFin, "Box Office USD", "Índice Global")
\t\t\tVAR Kpi4Lbl = IF(HasFin, "ROI / Pop.", "Audiencia")
\t\t\tVAR Kpi4Val = IF(HasFin, IF(RoiVal <> 0, FORMAT(RoiVal, "+0%;-0%;0%"), TPop), TAud)
\t\t\tVAR Kpi4Sub = IF(HasFin, "Pop: " & TPop, "Tono: " & TTone)
\t\t\tVAR PosterHtml =
\t\t\t    IF(
\t\t\t        TPoster <> "",
\t\t\t        "<img src='" & TPoster & "' style='width:152px;height:224px;border-radius:10px;object-fit:cover;border:2px solid #E50914;box-shadow:0 8px 22px rgba(0,0,0,0.65);flex-shrink:0;'/>",
\t\t\t        "<div style='width:152px;height:224px;border-radius:10px;background:linear-gradient(135deg,#1E293B,#0F172A);border:2px dashed #334155;display:flex;align-items:center;justify-content:center;text-align:center;padding:12px;color:#64748B;font-size:12px;flex-shrink:0;'>Portada HD<br/>TMDb</div>"
\t\t\t    )
\t\t\tVAR CrewCards =
\t\t\t    CONCATENATEX(
\t\t\t        TOPN(3, FILTER(ALL(Dim_Talento_TMDB), Dim_Talento_TMDB[show_id] = TargetShowId && Dim_Talento_TMDB[role_type] <> "Actor / Elenco"), Dim_Talento_TMDB[billing_order], ASC, Dim_Talento_TMDB[person_id], ASC),
\t\t\t        "<div style='display:flex;align-items:center;gap:8px;background:#0F172A;border:1px solid #1E293B;border-radius:8px;padding:6px 10px;'>" &
\t\t\t        IF(Dim_Talento_TMDB[profile_url] <> "", "<img src='" & Dim_Talento_TMDB[profile_url] & "' style='width:36px;height:36px;border-radius:50%;object-fit:cover;border:1.5px solid #F59E0B;flex-shrink:0;'/>", "<div style='width:36px;height:36px;border-radius:50%;background:#1E293B;color:#F59E0B;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:12px;flex-shrink:0;'>DIR</div>") &
\t\t\t        "<div style='min-width:0;'><div style='font-size:11px;font-weight:700;color:#F8FAFC;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>" & Dim_Talento_TMDB[person_name] & "</div>" &
\t\t\t        "<div style='font-size:9px;color:#F59E0B;font-weight:600;'>" & Dim_Talento_TMDB[role_type] & "</div></div></div>",
\t\t\t        "",
\t\t\t        Dim_Talento_TMDB[billing_order], ASC
\t\t\t    )
\t\t\tVAR CastCards =
\t\t\t    CONCATENATEX(
\t\t\t        TOPN(5, FILTER(ALL(Dim_Talento_TMDB), Dim_Talento_TMDB[show_id] = TargetShowId && Dim_Talento_TMDB[role_type] = "Actor / Elenco"), Dim_Talento_TMDB[billing_order], ASC, Dim_Talento_TMDB[popularity], DESC, Dim_Talento_TMDB[person_id], ASC),
\t\t\t        "<div style='background:#0F172A;border:1px solid #1E293B;border-radius:10px;padding:10px 8px;display:flex;flex-direction:column;align-items:center;text-align:center;'>" &
\t\t\t        IF(Dim_Talento_TMDB[profile_url] <> "", "<img src='" & Dim_Talento_TMDB[profile_url] & "' style='width:64px;height:64px;border-radius:50%;object-fit:cover;border:2px solid #38BDF8;margin-bottom:6px;'/>", "<div style='width:64px;height:64px;border-radius:50%;background:#1E293B;color:#38BDF8;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:16px;margin-bottom:6px;'>★</div>") &
\t\t\t        "<div style='font-size:11px;font-weight:700;color:#F8FAFC;line-height:1.25;'>" & Dim_Talento_TMDB[person_name] & "</div>" &
\t\t\t        "<div style='font-size:10px;color:#38BDF8;margin-top:3px;line-height:1.2;'>" & Dim_Talento_TMDB[character_or_job] & "</div></div>",
\t\t\t        "",
\t\t\t        Dim_Talento_TMDB[billing_order], ASC
\t\t\t    )
\t\t\tRETURN
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#111827;border:1px solid #1F2937;border-radius:12px;padding:12px 14px;font-family:Segoe UI,sans-serif;display:flex;flex-direction:column;gap:10px;overflow:hidden;'>" &
\t\t\t"<div style='display:flex;gap:18px;align-items:stretch;'>" &
\t\t\tPosterHtml &
\t\t\t"<div style='flex:1;min-width:0;display:flex;flex-direction:column;justify-content:space-between;'>" &
\t\t\t"<div><div style='display:flex;align-items:center;gap:8px;margin-bottom:4px;'><span style='background:#E50914;color:#FFF;padding:2px 8px;border-radius:4px;font-size:10px;font-weight:800;'>" & TType & "</span><span style='background:#1E293B;color:#38BDF8;padding:2px 8px;border-radius:4px;font-size:10px;font-weight:700;'>" & TYear & " · " & TLang & "</span><span style='font-size:11px;color:#94A3B8;'>" & TProd & "</span></div>" &
\t\t\t"<div style='font-size:22px;font-weight:800;color:#F8FAFC;line-height:1.15;'>" & TTitle & "</div>" &
\t\t\t"<div style='font-size:11px;color:#94A3B8;font-style:italic;margin-top:4px;'>" & TTag & "</div></div>" &
\t\t\t"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0;'>" &
\t\t\t"<div style='background:#0F172A;border:1px solid #1E293B;border-top:2px solid #E50914;border-radius:8px;padding:8px;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>Rating TMDb</div><div style='font-size:17px;font-weight:800;color:#F8FAFC;'>★ " & TRat & "</div><div style='font-size:9px;color:#64748B;'>" & TVotes & " votos</div></div>" &
\t\t\t"<div style='background:#0F172A;border:1px solid #1E293B;border-top:2px solid #F59E0B;border-radius:8px;padding:8px;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>" & Kpi2Lbl & "</div><div style='font-size:16px;font-weight:800;color:#F59E0B;'>" & Kpi2Val & "</div><div style='font-size:9px;color:#64748B;'>" & Kpi2Sub & "</div></div>" &
\t\t\t"<div style='background:#0F172A;border:1px solid #1E293B;border-top:2px solid #10B981;border-radius:8px;padding:8px;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>" & Kpi3Lbl & "</div><div style='font-size:16px;font-weight:800;color:#10B981;'>" & Kpi3Val & "</div><div style='font-size:9px;color:#64748B;'>" & Kpi3Sub & "</div></div>" &
\t\t\t"<div style='background:#0F172A;border:1px solid #1E293B;border-top:2px solid #38BDF8;border-radius:8px;padding:8px;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>" & Kpi4Lbl & "</div><div style='font-size:14px;font-weight:800;color:#38BDF8;'>" & Kpi4Val & "</div><div style='font-size:9px;color:#64748B;'>" & Kpi4Sub & "</div></div></div>" &
\t\t\t"<div><div style='font-size:10px;color:#F59E0B;font-weight:800;text-transform:uppercase;margin-bottom:6px;'>Dirección & Producción</div><div style='display:grid;grid-template-columns:repeat(3,1fr);gap:8px;'>" & IF(CrewCards <> "", CrewCards, "<div style='font-size:10px;color:#64748B;'>Sin créditos de dirección registrados</div>") & "</div></div></div></div>" &
\t\t\t"<div style='border-top:1px solid #1F2937;padding-top:12px;flex:1;display:flex;flex-direction:column;'>" &
\t\t\t"<div style='font-size:11px;color:#38BDF8;font-weight:800;text-transform:uppercase;letter-spacing:0.6px;margin-bottom:8px;'>Elenco Principal & Personajes</div>" &
\t\t\t"<div style='display:grid;grid-template-columns:repeat(5,1fr);gap:10px;flex:1;'>" & IF(CastCards <> "", CastCards, "<div style='font-size:11px;color:#64748B;'>Sin elenco registrado</div>") & "</div></div></div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}

\tmeasure 'HTML_KPI_Board_1x5' =
\t\t\tVAR vTotal = FORMAT([Total Títulos], "#,##0")
\t\t\tVAR vMovies = FORMAT([Total Películas], "#,##0")
\t\t\tVAR vShows = FORMAT([Total Series], "#,##0")
\t\t\tVAR vPctM = FORMAT([% Películas], "0.0%")
\t\t\tVAR vDur = FORMAT([Duración Promedio Min], "#,##0.0") & " min"
\t\t\tVAR vLag = FORMAT([Lag Adquisición Promedio], "0.0") & " años"
\t\t\tVAR vMatch = FORMAT([Similitud Top1 Promedio], "0.0%")
\t\t\tRETURN
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;display:grid;grid-template-columns:repeat(5,1fr);gap:12px;padding:6px 4px;font-family:Segoe UI,sans-serif;background:transparent;'>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #E50914;border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;justify-content:space-between;'><div style='font-size:11px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>Catálogo Total</div><div style='font-size:26px;font-weight:800;color:#F8FAFC;'>" & vTotal & "</div><div style='font-size:11px;color:#10B981;'>100% Auditado · Kimball</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #38BDF8;border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;justify-content:space-between;'><div style='font-size:11px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>Mix Películas / Series</div><div style='font-size:22px;font-weight:800;color:#F8FAFC;'>" & vMovies & " / " & vShows & "</div><div style='font-size:11px;color:#38BDF8;'>" & vPctM & " Películas</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #F59E0B;border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;justify-content:space-between;'><div style='font-size:11px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>Duración Media Cine</div><div style='font-size:26px;font-weight:800;color:#F8FAFC;'>" & vDur & "</div><div style='font-size:11px;color:#F59E0B;'>Series: " & FORMAT([Temporadas Promedio], "0.0") & " temp.</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #A855F7;border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;justify-content:space-between;'><div style='font-size:11px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>Lag de Adquisición</div><div style='font-size:26px;font-weight:800;color:#F8FAFC;'>" & vLag & "</div><div style='font-size:11px;color:#C084FC;'>Estrenos mismo año: " & FORMAT([% Estrenos Mismo Año], "0.0%") & "</div></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #10B981;border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;justify-content:space-between;'><div style='font-size:11px;color:#94A3B8;text-transform:uppercase;font-weight:700;'>Match NLP Top-1</div><div style='font-size:26px;font-weight:800;color:#10B981;'>" & vMatch & "</div><div style='font-size:11px;color:#94A3B8;'>TF-IDF Cosine Similarity</div></div>" &
\t\t\t"</div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}

\tmeasure 'HTML_Recomendador_Interactivo' =
\t\t\tVAR TargetShowId =
\t\t\t    IF(
\t\t\t        HASONEVALUE(Fact_Titulos[show_id]),
\t\t\t        SELECTEDVALUE(Fact_Titulos[show_id]),
\t\t\t        COALESCE(
\t\t\t            MAXX(
\t\t\t                TOPN(
\t\t\t                    1,
\t\t\t                    FILTER(Fact_TMDB_Enriquecido, Fact_TMDB_Enriquecido[poster_url] <> ""),
\t\t\t                    Fact_TMDB_Enriquecido[tmdb_rating], DESC,
\t\t\t                    Fact_TMDB_Enriquecido[tmdb_votes], DESC,
\t\t\t                    Fact_TMDB_Enriquecido[tmdb_id], ASC
\t\t\t                ),
\t\t\t                Fact_TMDB_Enriquecido[show_id]
\t\t\t            ),
\t\t\t            MAXX(TOPN(1, Fact_Titulos, Fact_Titulos[release_year], DESC, Fact_Titulos[show_id], ASC), Fact_Titulos[show_id])
\t\t\t        )
\t\t\t    )
\t\t\tVAR SelTitle = COALESCE(LOOKUPVALUE(Fact_Titulos[title], Fact_Titulos[show_id], TargetShowId), "Sin título")
\t\t\tVAR SelType = COALESCE(LOOKUPVALUE(Fact_Titulos[type], Fact_Titulos[show_id], TargetShowId), "Movie")
\t\t\tVAR SelYear = FORMAT(COALESCE(LOOKUPVALUE(Fact_Titulos[release_year], Fact_Titulos[show_id], TargetShowId), 0), "0")
\t\t\tVAR SelRating = COALESCE(LOOKUPVALUE(Fact_Titulos[rating], Fact_Titulos[show_id], TargetShowId), "NR")
\t\t\tVAR SelDur = COALESCE(LOOKUPVALUE(Fact_Titulos[duration_raw], Fact_Titulos[show_id], TargetShowId), "-")
\t\t\tVAR SelLag = FORMAT(COALESCE(LOOKUPVALUE(Fact_Titulos[acquisition_lag_years], Fact_Titulos[show_id], TargetShowId), 0), "0") & " años"
\t\t\tVAR SelTone = COALESCE(LOOKUPVALUE(Fact_Titulos[tone_label], Fact_Titulos[show_id], TargetShowId), "NLP")
\t\t\tVAR SelCluster = COALESCE(LOOKUPVALUE(Fact_Titulos[cluster_name], Fact_Titulos[show_id], TargetShowId), "NLP Cluster")
\t\t\tVAR SelDesc = COALESCE(LOOKUPVALUE(Fact_Titulos[description], Fact_Titulos[show_id], TargetShowId), "")
\t\t\tVAR SelPoster = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[poster_url], Fact_TMDB_Enriquecido[show_id], TargetShowId), "")
\t\t\tVAR TmdbRatVal = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[tmdb_rating], Fact_TMDB_Enriquecido[show_id], TargetShowId), 0)
\t\t\tVAR SelTmdbRat = IF(TmdbRatVal > 0, "★ " & FORMAT(TmdbRatVal, "0.0"), "N/D")
\t\t\tVAR SelDir = COALESCE(CONCATENATEX(TOPN(2, FILTER(ALL(Bridge_Director), Bridge_Director[show_id] = TargetShowId), Bridge_Director[director], ASC), Bridge_Director[director], ", "), "No especificado")
\t\t\tVAR SelCast = COALESCE(CONCATENATEX(TOPN(4, FILTER(ALL(Bridge_Elenco), Bridge_Elenco[show_id] = TargetShowId), Bridge_Elenco[actor], ASC), Bridge_Elenco[actor], ", "), "No especificado")
\t\t\tVAR MiniCastPhotos =
\t\t\t    CONCATENATEX(
\t\t\t        TOPN(4, FILTER(ALL(Dim_Talento_TMDB), Dim_Talento_TMDB[show_id] = TargetShowId && Dim_Talento_TMDB[profile_url] <> ""), Dim_Talento_TMDB[billing_order], ASC, Dim_Talento_TMDB[person_id], ASC),
\t\t\t        "<div style='display:flex;align-items:center;gap:5px;background:#0F172A;border:1px solid #1E293B;border-radius:16px;padding:2px 8px 2px 2px;'>" &
\t\t\t        "<img src='" & Dim_Talento_TMDB[profile_url] & "' style='width:24px;height:24px;border-radius:50%;object-fit:cover;border:1px solid #38BDF8;'/>" &
\t\t\t        "<span style='font-size:10px;color:#E2E8F0;white-space:nowrap;'>" & Dim_Talento_TMDB[person_name] & "</span></div>",
\t\t\t        "",
\t\t\t        Dim_Talento_TMDB[billing_order], ASC
\t\t\t    )
\t\t\tVAR PosterBox =
\t\t\t    IF(
\t\t\t        SelPoster <> "",
\t\t\t        "<img src='" & SelPoster & "' style='width:128px;height:186px;border-radius:10px;object-fit:cover;border:2px solid #E50914;box-shadow:0 8px 20px rgba(0,0,0,0.65);flex-shrink:0;'/>",
\t\t\t        "<div style='width:128px;height:186px;border-radius:10px;background:linear-gradient(160deg,#1F2937 0%,#0F172A 100%);border:2px solid #E50914;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:10px;flex-shrink:0;'><div style='font-size:10px;color:#E50914;font-weight:800;letter-spacing:1px;'>" & SelType & "</div><div style='font-size:13px;font-weight:800;color:#F8FAFC;margin:6px 0;line-height:1.2;'>" & SelTitle & "</div><div style='font-size:10px;color:#38BDF8;'>" & SelYear & " · " & SelRating & "</div></div>"
\t\t\t    )
\t\t\tVAR RecRows =
\t\t\t    CONCATENATEX(
\t\t\t        TOPN(5, FILTER(ALL(Fact_Recomendaciones), Fact_Recomendaciones[show_id] = TargetShowId), Fact_Recomendaciones[rec_rank], ASC),
\t\t\t        VAR Pct = INT(ROUND(Fact_Recomendaciones[similarity_score] * 100, 0))
\t\t\t        VAR RecImg = COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[poster_url], Fact_TMDB_Enriquecido[show_id], Fact_Recomendaciones[rec_show_id]), "")
\t\t\t        RETURN
\t\t\t        "<div style='background:#0F172A;border:1px solid #1E293B;border-radius:8px;padding:7px 10px;margin-bottom:6px;display:flex;gap:10px;align-items:center;'>" &
\t\t\t        IF(RecImg <> "", "<img src='" & RecImg & "' style='width:30px;height:44px;border-radius:4px;object-fit:cover;flex-shrink:0;'/>", "") &
\t\t\t        "<div style='flex:1;min-width:0;'><div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:2px;'>" &
\t\t\t        "<span style='font-weight:700;font-size:12px;color:#F8FAFC;'>#" & Fact_Recomendaciones[rec_rank] & " " & Fact_Recomendaciones[rec_title] & "</span>" &
\t\t\t        "<span style='background:#064E3B;color:#34D399;padding:2px 8px;border-radius:12px;font-size:10px;font-weight:700;'>" & Pct & "% Match</span></div>" &
\t\t\t        "<div style='font-size:10px;color:#94A3B8;margin-bottom:4px;'>" & Fact_Recomendaciones[rec_type] & " · " & Fact_Recomendaciones[rec_release_year] & " · " & Fact_Recomendaciones[rec_rating] & " · " & Fact_Recomendaciones[rec_primary_genre] & "</div>" &
\t\t\t        "<div style='width:100%;height:5px;background:#1E293B;border-radius:4px;overflow:hidden;'><div style='width:" & Pct & "%;height:100%;background:linear-gradient(90deg,#E50914,#F59E0B);'></div></div></div></div>",
\t\t\t        "",
\t\t\t        Fact_Recomendaciones[rec_rank], ASC
\t\t\t    )
\t\t\tRETURN
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#111827;border:1px solid #1F2937;border-radius:12px;padding:10px 14px;font-family:Segoe UI,sans-serif;color:#F8FAFC;display:flex;flex-direction:column;gap:8px;overflow:hidden;'>" &
\t\t\t"<div style='display:flex;gap:16px;border-bottom:1px solid #1F2937;padding-bottom:10px;'>" &
\t\t\tPosterBox &
\t\t\t"<div style='flex:1;min-width:0;display:flex;flex-direction:column;justify-content:space-between;'>" &
\t\t\t"<div><div style='display:flex;gap:6px;align-items:center;margin-bottom:3px;'><span style='background:#E50914;color:#FFF;padding:2px 7px;border-radius:4px;font-size:10px;font-weight:800;'>" & SelType & "</span><span style='background:#1E293B;color:#38BDF8;padding:2px 7px;border-radius:4px;font-size:10px;font-weight:700;'>" & SelYear & "</span><span style='background:#1E293B;color:#F59E0B;padding:2px 7px;border-radius:4px;font-size:10px;font-weight:700;'>" & SelRating & "</span><span style='font-size:10px;color:#94A3B8;'>" & SelCluster & "</span></div>" &
\t\t\t"<div style='font-size:20px;font-weight:800;line-height:1.15;margin:2px 0;'>" & SelTitle & "</div>" &
\t\t\t"<div style='font-size:11px;color:#CBD5E1;line-height:1.3;margin-top:3px;'>" & SelDesc & "</div></div>" &
\t\t\t"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:6px 0;'>" &
\t\t\t"<div style='background:#0F172A;border:1px solid #1E293B;border-radius:6px;padding:5px 8px;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;'>Duración</div><div style='font-size:13px;font-weight:800;color:#F8FAFC;'>" & SelDur & "</div></div>" &
\t\t\t"<div style='background:#0F172A;border:1px solid #1E293B;border-radius:6px;padding:5px 8px;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;'>Lag Adq.</div><div style='font-size:13px;font-weight:800;color:#A855F7;'>" & SelLag & "</div></div>" &
\t\t\t"<div style='background:#0F172A;border:1px solid #1E293B;border-radius:6px;padding:5px 8px;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;'>Tono NLP</div><div style='font-size:12px;font-weight:800;color:#38BDF8;'>" & SelTone & "</div></div>" &
\t\t\t"<div style='background:#0F172A;border:1px solid #1E293B;border-radius:6px;padding:5px 8px;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;'>TMDb</div><div style='font-size:13px;font-weight:800;color:#F59E0B;'>" & SelTmdbRat & "</div></div></div>" &
\t\t\tIF(MiniCastPhotos <> "", "<div style='display:flex;flex-wrap:wrap;gap:6px;'>" & MiniCastPhotos & "</div>", "<div style='font-size:10px;color:#94A3B8;'><strong style='color:#F59E0B;'>Director:</strong> " & SelDir & " &nbsp;|&nbsp; <strong style='color:#38BDF8;'>Elenco:</strong> " & SelCast & "</div>") &
\t\t\t"</div></div>" &
\t\t\t"<div style='flex:1;overflow:hidden;'><div style='font-size:10px;color:#10B981;font-weight:800;letter-spacing:0.8px;text-transform:uppercase;margin-bottom:4px;'>TOP 5 RECOMENDACIONES SEMÁNTICAS (IA)</div>" & RecRows & "</div></div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}

\tmeasure 'HTML_Cluster_Insights' =
\t\t\tVAR RowsHtml =
\t\t\t    CONCATENATEX(
\t\t\t        TOPN(8, Dim_Clusters, Dim_Clusters[titles_count], DESC, Dim_Clusters[cluster_id], ASC),
\t\t\t        "<div style='display:flex;justify-content:space-between;align-items:center;padding:8px 10px;border-bottom:1px solid #1E293B;'>" &
\t\t\t        "<div><div style='font-size:12px;font-weight:700;color:#F8FAFC;'>" & Dim_Clusters[cluster_name] & "</div>" &
\t\t\t        "<div style='font-size:10px;color:#94A3B8;'>" & Dim_Clusters[top_keywords] & "</div></div>" &
\t\t\t        "<span style='background:#1E293B;color:#38BDF8;padding:3px 9px;border-radius:12px;font-size:11px;font-weight:700;'>" & FORMAT(Dim_Clusters[titles_count], "#,##0") & "</span></div>",
\t\t\t        "",
\t\t\t        Dim_Clusters[titles_count], DESC
\t\t\t    )
\t\t\tRETURN
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#111827;border:1px solid #1F2937;border-radius:12px;padding:14px;font-family:Segoe UI,sans-serif;display:flex;flex-direction:column;overflow-y:auto;'>" &
\t\t\t"<div style='font-size:13px;font-weight:800;color:#F8FAFC;margin-bottom:8px;border-left:3px solid #E50914;padding-left:8px;'>CLUSTERS TEMÁTICOS NLP (K-MEANS · 8 SEGMENTOS)</div>" &
\t\t\t"<div style='flex:1;overflow-y:auto;'>" & RowsHtml & "</div></div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}

\tmeasure 'HTML_Hallazgos_Decisiones' =
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#0B0F19;padding:6px;font-family:Segoe UI,sans-serif;color:#F8FAFC;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:12px;overflow-y:auto;'>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #E50914;border-radius:12px;padding:14px 16px;'><div style='font-size:13px;font-weight:800;color:#E50914;text-transform:uppercase;margin-bottom:8px;'>1. Hallazgos Clave del Catálogo (8,807 Títulos)</div>" &
\t\t\t"<ul style='margin:0;padding-left:16px;font-size:11.5px;color:#CBD5E1;line-height:1.55;'>" &
\t\t\t"<li><strong>Dominio del Cine:</strong> 69.6% son Películas (6,131) vs. 30.4% Series (2,676), con duración media de 99.6 min y 1.76 temporadas.</li>" &
\t\t\t"<li><strong>Estrategia de Adquisición:</strong> El lag promedio entre estreno y llegada a Netflix es de <strong>4.69 años</strong>, combinando catálogo histórico con originales del mismo año.</li>" &
\t\t\t"<li><strong>Cobertura TMDb (97.1%):</strong> 8,551 títulos enriquecidos, 8,477 portadas HD, 1,815 películas con taquilla real y 53,592 créditos con fotos.</li>" &
\t\t\t"<li><strong>Nichos de Alto Impacto:</strong> Animadas/Niños (1,413 títulos) y Terror (487) destacan por recurrencia; Navidad (155) e IA/Tech (159) generan picos estacionales y viralidad.</li></ul></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #10B981;border-radius:12px;padding:14px 16px;'><div style='font-size:13px;font-weight:800;color:#10B981;text-transform:uppercase;margin-bottom:8px;'>2. Conclusiones de Ciencia de Datos & Box Office</div>" &
\t\t\t"<ul style='margin:0;padding-left:16px;font-size:11.5px;color:#CBD5E1;line-height:1.55;'>" &
\t\t\t"<li><strong>Clustering NLP (TF-IDF + K-Means):</strong> 8 segmentos semánticos bien diferenciados revelan que Dramas Internacionales y Acción/Aventura concentran el mayor volumen.</li>" &
\t\t\t"<li><strong>Recomendación Semántica IA:</strong> El motor de similitud de coseno logra un <strong>51.87% de Match Top-1 promedio</strong> sobre 44,035 pares sin requerir historial de usuario.</li>" &
\t\t\t"<li><strong>Rentabilidad del Terror y Animación:</strong> El cine de Terror ofrece uno de los mejores retornos sobre inversión (bajo presupuesto, alta taquilla), mientras Animación lidera volumen familiar.</li>" &
\t\t\t"<li><strong>Audiencia Madura:</strong> Más del 45% del catálogo apunta a adultos (TV-MA/R), dejando espacio estratégico en contenido familiar y tech educativo.</li></ul></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #38BDF8;border-radius:12px;padding:14px 16px;'><div style='font-size:13px;font-weight:800;color:#38BDF8;text-transform:uppercase;margin-bottom:8px;'>3. Toma de Decisiones Estratégicas</div>" &
\t\t\t"<ul style='margin:0;padding-left:16px;font-size:11.5px;color:#CBD5E1;line-height:1.55;'>" &
\t\t\t"<li><strong>Inversión Estacional (Q4):</strong> Lanzar 4–6 producciones navideñas propias en noviembre garantiza retención familiar recurrente cada diciembre.</li>" &
\t\t\t"<li><strong>Portafolio de Alto ROI:</strong> Destinar presupuesto moderado a thrillers/terror de alto concepto maximiza retorno frente a blockbusters de alto riesgo.</li>" &
\t\t\t"<li><strong>Expansión IA & Tech:</strong> Con solo 159 títulos en un tema en auge global, invertir en thrillers y documentales de IA captura demanda insatisfecha.</li>" &
\t\t\t"<li><strong>Retención con Recomendador:</strong> Integrar similitud semántica (sinopsis + género) reduce el abandono por fatiga de decisión en los primeros 90 segundos.</li></ul></div>" &
\t\t\t"<div style='background:#111827;border:1px solid #1F2937;border-top:3px solid #F59E0B;border-radius:12px;padding:14px 16px;'><div style='font-size:13px;font-weight:800;color:#F59E0B;text-transform:uppercase;margin-bottom:8px;'>4. Qué Aprender de Este Proyecto (Data Science + BI)</div>" &
\t\t\t"<ul style='margin:0;padding-left:16px;font-size:11.5px;color:#CBD5E1;line-height:1.55;'>" &
\t\t\t"<li><strong>Arquitectura End-to-End:</strong> Cómo unir Kaggle + API REST (TMDb con rate-limiter y caché JSON) + Python ML (TF-IDF, K-Means, SVD) + Power BI (PBIP/TMDL).</li>" &
\t\t\t"<li><strong>Modelado Kimball Real:</strong> Uso correcto de tablas puente (Género, País, Director, Elenco) y relaciones de dirección única para evitar ambigüedad y auto-filtrado.</li>" &
\t\t\t"<li><strong>DAX + HTML/SVG Ejecutivo:</strong> Superar los límites visuales estándar creando fichas de cine interactivas, tarjetas adaptativas (cero N/D) y storytelling vivo.</li>" &
\t\t\t"<li><strong>Gobernanza y Calidad (QA):</strong> Validación de tipos en Power Query (cultura en-US, Int64 limpio) y Zero-Frown Gate antes de entregar a producción.</li></ul></div></div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}

\tmeasure 'HTML_Autor_Oficial_JPV' =
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#0B0F19;padding:10px;font-family:Segoe UI,sans-serif;color:#F8FAFC;display:flex;align-items:center;justify-content:center;overflow-y:auto;'>" &
\t\t\t"<div style='background:#111827;border:2px solid #E50914;border-radius:16px;padding:24px 28px;max-width:1060px;width:100%;box-shadow:0 14px 40px rgba(0,0,0,0.6);display:grid;grid-template-columns:1.35fr 1fr;gap:26px;align-items:center;'>" &
\t\t\t"<div><div style='display:flex;align-items:center;gap:16px;margin-bottom:16px;'>" &
\t\t\t"<img src='https://avatars.githubusercontent.com/u/38921558?v=4' style='width:92px;height:92px;border-radius:50%;object-fit:cover;border:3px solid #E50914;box-shadow:0 6px 18px rgba(229,9,20,0.4);flex-shrink:0;'/>" &
\t\t\t"<div><div style='font-size:22px;font-weight:900;color:#F8FAFC;'>Ing. Juancito Peña Vizcaíno</div>" &
\t\t\t"<div style='display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;'>" &
\t\t\t"<span style='background:#000000;color:#FFF;padding:3px 9px;border-radius:6px;font-size:10px;font-weight:700;'>Data Analyst</span>" &
\t\t\t"<span style='background:#DA291C;color:#FFF;padding:3px 9px;border-radius:6px;font-size:10px;font-weight:700;'>Full Stack Dev</span>" &
\t\t\t"<span style='background:#0D6EFD;color:#FFF;padding:3px 9px;border-radius:6px;font-size:10px;font-weight:700;'>AI & API Expert</span>" &
\t\t\t"<span style='background:#FFC107;color:#000;padding:3px 9px;border-radius:6px;font-size:10px;font-weight:800;'>Líder I+D+i</span></div></div></div>" &
\t\t\t"<p style='font-size:12.5px;color:#E2E8F0;line-height:1.65;margin:0 0 12px 0;'><strong>Ingeniero en Sistemas y Computación</strong> con Postgrado en <strong>Ingeniería de Software</strong> y Maestría en <strong>Sistemas Mención Gerencial</strong> (<em>Universidad Dominicana O&M</em>). Con más de <strong>15 años de trayectoria</strong>, transformo problemas de alta complejidad en soluciones escalables. Enfocado en <strong>I+D+i</strong>, arquitecturas de <strong>IA Generativa (RAG / LLMs)</strong>, agentes autónomos con bases de datos y orquestación de APIs empresariales.</p>" &
\t\t\t"<p style='font-size:12.5px;color:#CBD5E1;line-height:1.65;margin:0;'>🔬 <strong>Mi motor es el aprendizaje a través de los retos:</strong> me apasionan los casos de uso reales, las pruebas técnicas rigurosas y el diseño de soluciones directas. 🎓 Como <strong>docente universitario</strong> y creador del canal educativo <strong style='color:#38BDF8;'>@JuancitoDevV</strong>, comparto conocimiento práctico mediante proyectos de código abierto. 🚀</p></div>" &
\t\t\t"<div style='background:#0F172A;border:1px solid #1E293B;border-radius:12px;padding:18px;display:flex;flex-direction:column;gap:14px;'>" &
\t\t\t"<div><div style='font-size:12px;font-weight:800;color:#F59E0B;text-transform:uppercase;margin-bottom:8px;'>Ecosistema de Tecnologías</div>" &
\t\t\t"<div style='display:flex;flex-wrap:wrap;gap:6px;font-size:11px;'>" &
\t\t\t"<span style='background:#1E293B;color:#F8FAFC;padding:4px 9px;border-radius:6px;'>Power BI / DAX / TMDL</span>" &
\t\t\t"<span style='background:#1E293B;color:#F8FAFC;padding:4px 9px;border-radius:6px;'>Python / ML / NLP</span>" &
\t\t\t"<span style='background:#1E293B;color:#F8FAFC;padding:4px 9px;border-radius:6px;'>SQL Server / PostgreSQL</span>" &
\t\t\t"<span style='background:#1E293B;color:#F8FAFC;padding:4px 9px;border-radius:6px;'>C# / .NET / MAUI</span>" &
\t\t\t"<span style='background:#1E293B;color:#F8FAFC;padding:4px 9px;border-radius:6px;'>React / Next.js / HTML5</span>" &
\t\t\t"<span style='background:#1E293B;color:#F8FAFC;padding:4px 9px;border-radius:6px;'>IA Generativa / LLMs / APIs</span></div></div>" &
\t\t\t"<div><div style='font-size:12px;font-weight:800;color:#38BDF8;text-transform:uppercase;margin-bottom:8px;'>Canales Oficiales</div>" &
\t\t\t"<div style='display:flex;flex-direction:column;gap:6px;font-size:11.5px;color:#CBD5E1;'>" &
\t\t\t"<div>🔗 <strong>LinkedIn:</strong> linkedin.com/in/juancitopeña</div>" &
\t\t\t"<div>▶️ <strong>YouTube:</strong> youtube.com/@JuancitoDevV</div>" &
\t\t\t"<div>💻 <strong>GitHub:</strong> github.com/JUANCITOPENA</div>" &
\t\t\t"<div>🐦 <strong>X / Instagram:</strong> @JuancitoPenaV · @juancito.pena.v</div>" &
\t\t\t"<div>✉️ <strong>Email:</strong> juancito.pena@gmail.com</div></div></div>" &
\t\t\t"<div style='border-top:1px solid #1E293B;padding-top:10px;font-size:10px;color:#64748B;text-align:center;'>© 2026 Ing. Juancito Peña Vizcaíno · Streaming Analytics & Data Science 360</div></div></div></div>"
\t\tdisplayFolder: 04. Visuales HTML
\t\tlineageTag: {uid()}

\tcolumn Dummy
\t\tdataType: string
\t\tisHidden
\t\tlineageTag: {uid()}
\t\tsummarizeBy: none
\t\tsourceColumn: Dummy

\tpartition _Medidas = m
\t\tmode: import
\t\tsource =
\t\t\tlet
\t\t\t    Origen = #table(type table [Dummy = text], {{{{"OK"}}}})
\t\t\tin
\t\t\t    Origen
"""
    def theme_measures_tmdl(suffix: str, flag_col: str, title_str: str, insight_str: str, accent: str) -> str:
        return f"""
\tmeasure 'HTML_Story_{suffix}' =
\t\t\tVAR vCount = COALESCE(CALCULATE([Total Títulos], Fact_Titulos[{flag_col}] = "Sí"), 0)
\t\t\tVAR vRat = COALESCE(CALCULATE([Rating TMDb Promedio], Fact_Titulos[{flag_col}] = "Sí"), 0)
\t\t\tVAR vRev = COALESCE(CALCULATE([Taquilla Total USD], Fact_Titulos[{flag_col}] = "Sí"), 0)
\t\t\tVAR vRoi = COALESCE(CALCULATE([ROI Promedio %], Fact_Titulos[{flag_col}] = "Sí"), 0)
\t\t\tRETURN
\t\t\t"<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#111827;border:1px solid #1F2937;border-left:4px solid {accent};border-radius:10px;padding:10px 16px;font-family:Segoe UI,sans-serif;display:grid;grid-template-columns:1.5fr repeat(4,1fr);gap:12px;align-items:center;'>" &
\t\t\t"<div><div style='font-size:14px;font-weight:800;color:#F8FAFC;'>{title_str}</div><div style='font-size:10.5px;color:#94A3B8;line-height:1.35;margin-top:3px;'>{insight_str}</div></div>" &
\t\t\t"<div style='background:#0F172A;border-radius:8px;padding:8px 10px;border-top:2px solid {accent};'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;'>Títulos</div><div style='font-size:20px;font-weight:800;color:#F8FAFC;'>" & FORMAT(vCount, "#,##0") & "</div></div>" &
\t\t\t"<div style='background:#0F172A;border-radius:8px;padding:8px 10px;border-top:2px solid #F59E0B;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;'>Rating TMDb</div><div style='font-size:20px;font-weight:800;color:#F59E0B;'>★ " & FORMAT(vRat, "0.00") & "</div></div>" &
\t\t\t"<div style='background:#0F172A;border-radius:8px;padding:8px 10px;border-top:2px solid #10B981;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;'>Taquilla Global</div><div style='font-size:20px;font-weight:800;color:#10B981;'>$" & FORMAT(vRev / 1000000, "#,##0.0") & "M</div></div>" &
\t\t\t"<div style='background:#0F172A;border-radius:8px;padding:8px 10px;border-top:2px solid #38BDF8;'><div style='font-size:9px;color:#94A3B8;text-transform:uppercase;'>ROI Box Office</div><div style='font-size:20px;font-weight:800;color:#38BDF8;'>" & FORMAT(vRoi, "0.0%") & "</div></div></div>"
\t\tdisplayFolder: 06. Storytelling Temático
\t\tlineageTag: {uid()}

\tmeasure 'HTML_Top6_{suffix}' =
\t\t\tVAR IsOne = HASONEVALUE(Fact_Titulos[show_id])
\t\t\tVAR OneId = IF(IsOne, SELECTEDVALUE(Fact_Titulos[show_id]), "")
\t\t\tVAR OnePoster = IF(IsOne, COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[poster_url], Fact_TMDB_Enriquecido[show_id], OneId), ""), "")
\t\t\tVAR OneTitle = IF(IsOne, COALESCE(LOOKUPVALUE(Fact_Titulos[title], Fact_Titulos[show_id], OneId), ""), "")
\t\t\tVAR OneType = IF(IsOne, COALESCE(LOOKUPVALUE(Fact_Titulos[type], Fact_Titulos[show_id], OneId), ""), "")
\t\t\tVAR OneYear = IF(IsOne, FORMAT(COALESCE(LOOKUPVALUE(Fact_Titulos[release_year], Fact_Titulos[show_id], OneId), 0), "0"), "")
\t\t\tVAR OneDur = IF(IsOne, COALESCE(LOOKUPVALUE(Fact_Titulos[duration_raw], Fact_Titulos[show_id], OneId), "-"), "")
\t\t\tVAR OneDesc = IF(IsOne, COALESCE(LOOKUPVALUE(Fact_Titulos[description], Fact_Titulos[show_id], OneId), ""), "")
\t\t\tVAR OneRat = IF(IsOne, FORMAT(COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[tmdb_rating], Fact_TMDB_Enriquecido[show_id], OneId), 0), "0.0"), "0.0")
\t\t\tVAR OneVotes = IF(IsOne, FORMAT(COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[tmdb_votes], Fact_TMDB_Enriquecido[show_id], OneId), 0), "#,##0"), "0")
\t\t\tVAR OnePop = IF(IsOne, FORMAT(COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[popularity], Fact_TMDB_Enriquecido[show_id], OneId), 0), "#,##0.0"), "0")
\t\t\tVAR OneBud = IF(IsOne, COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[budget_usd], Fact_TMDB_Enriquecido[show_id], OneId), 0), 0)
\t\t\tVAR OneRev = IF(IsOne, COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[revenue_usd], Fact_TMDB_Enriquecido[show_id], OneId), 0), 0)
\t\t\tVAR OneProd = IF(IsOne, COALESCE(LOOKUPVALUE(Fact_TMDB_Enriquecido[production_company], Fact_TMDB_Enriquecido[show_id], OneId), "Netflix"), "")
\t\t\tVAR OneCast =
\t\t\t    IF(
\t\t\t        IsOne,
\t\t\t        CONCATENATEX(
\t\t\t            TOPN(4, FILTER(ALL(Dim_Talento_TMDB), Dim_Talento_TMDB[show_id] = OneId && Dim_Talento_TMDB[profile_url] <> ""), Dim_Talento_TMDB[billing_order], ASC, Dim_Talento_TMDB[person_id], ASC),
\t\t\t            "<div style='display:flex;align-items:center;gap:6px;background:#0F172A;border:1px solid #1E293B;border-radius:20px;padding:3px 9px 3px 3px;'>" &
\t\t\t            "<img src='" & Dim_Talento_TMDB[profile_url] & "' style='width:26px;height:26px;border-radius:50%;object-fit:cover;border:1.5px solid {accent};'/>" &
\t\t\t            "<span style='font-size:10px;color:#F8FAFC;font-weight:600;'>" & Dim_Talento_TMDB[person_name] & "</span></div>",
\t\t\t            "",
\t\t\t            Dim_Talento_TMDB[billing_order], ASC
\t\t\t        ),
\t\t\t        ""
\t\t\t    )
\t\t\tVAR SingleView =
\t\t\t    "<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#111827;border:1px solid #1F2937;border-top:3px solid {accent};border-radius:12px;padding:10px 14px;font-family:Segoe UI,sans-serif;display:flex;flex-direction:column;align-items:center;justify-content:space-between;overflow:hidden;gap:6px;'>" &
\t\t\t    IF(OnePoster <> "", "<img src='" & OnePoster & "' style='width:142px;height:208px;border-radius:10px;object-fit:cover;border:2.5px solid {accent};box-shadow:0 10px 24px rgba(0,0,0,0.7);flex-shrink:0;'/>", "<div style='width:142px;height:208px;border-radius:10px;background:#0F172A;border:2px dashed {accent};display:flex;align-items:center;justify-content:center;color:#94A3B8;font-size:12px;'>Sin Portada</div>") &
\t\t\t    "<div style='text-align:center;width:100%;'><div style='font-size:16px;font-weight:900;color:#F8FAFC;line-height:1.15;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>" & OneTitle & "</div>" &
\t\t\t    "<div style='font-size:10px;color:#38BDF8;margin-top:2px;'>" & OneType & " · " & OneYear & " · " & OneDur & " · " & OneProd & "</div></div>" &
\t\t\t    "<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:6px;width:100%;'>" &
\t\t\t    "<div style='background:#0F172A;border:1px solid #1E293B;border-radius:8px;padding:5px;text-align:center;'><div style='font-size:8.5px;color:#94A3B8;'>RATING</div><div style='font-size:13px;font-weight:800;color:#F59E0B;'>★ " & OneRat & "</div><div style='font-size:8px;color:#64748B;'>" & OneVotes & " votos</div></div>" &
\t\t\t    "<div style='background:#0F172A;border:1px solid #1E293B;border-radius:8px;padding:5px;text-align:center;'><div style='font-size:8.5px;color:#94A3B8;'>PRESUP.</div><div style='font-size:12px;font-weight:800;color:#F8FAFC;'>" & IF(OneBud > 0, "$" & FORMAT(OneBud / 1000000, "#,##0.0") & "M", OneDur) & "</div></div>" &
\t\t\t    "<div style='background:#0F172A;border:1px solid #1E293B;border-radius:8px;padding:5px;text-align:center;'><div style='font-size:8.5px;color:#94A3B8;'>TAQUILLA</div><div style='font-size:12px;font-weight:800;color:#10B981;'>" & IF(OneRev > 0, "$" & FORMAT(OneRev / 1000000, "#,##0.0") & "M", "Streaming") & "</div></div>" &
\t\t\t    "<div style='background:#0F172A;border:1px solid #1E293B;border-radius:8px;padding:5px;text-align:center;'><div style='font-size:8.5px;color:#94A3B8;'>POPULAR.</div><div style='font-size:13px;font-weight:800;color:#38BDF8;'>" & OnePop & "</div></div></div>" &
\t\t\t    "<div style='font-size:10.5px;color:#CBD5E1;line-height:1.35;text-align:center;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;'>" & OneDesc & "</div>" &
\t\t\t    IF(OneCast <> "", "<div style='display:flex;flex-wrap:wrap;justify-content:center;gap:5px;width:100%;'>" & OneCast & "</div>", "") &
\t\t\t    "</div>"
\t\t\tVAR Cards =
\t\t\t    CALCULATE(
\t\t\t        CONCATENATEX(
\t\t\t            TOPN(6, FILTER(Fact_TMDB_Enriquecido, Fact_TMDB_Enriquecido[poster_url] <> ""), Fact_TMDB_Enriquecido[popularity], DESC, Fact_TMDB_Enriquecido[tmdb_rating], DESC, Fact_TMDB_Enriquecido[tmdb_id], ASC),
\t\t\t            VAR vRevM = IF(Fact_TMDB_Enriquecido[revenue_usd] > 0, "Taq: $" & FORMAT(Fact_TMDB_Enriquecido[revenue_usd] / 1000000, "#,##0.0") & "M", "Pop: " & FORMAT(Fact_TMDB_Enriquecido[popularity], "#,##0.0"))
\t\t\t            RETURN
\t\t\t            "<div style='background:#0F172A;border:1px solid #1E293B;border-radius:10px;padding:8px;display:flex;gap:10px;align-items:center;'>" &
\t\t\t            "<img src='" & Fact_TMDB_Enriquecido[poster_url] & "' style='width:58px;height:86px;border-radius:6px;object-fit:cover;border:1.5px solid {accent};flex-shrink:0;'/>" &
\t\t\t            "<div style='min-width:0;flex:1;'><div style='font-size:12px;font-weight:800;color:#F8FAFC;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>" & Fact_TMDB_Enriquecido[title] & "</div>" &
\t\t\t            "<div style='font-size:10px;color:#94A3B8;margin:2px 0;'>" & Fact_TMDB_Enriquecido[type] & " · " & Fact_TMDB_Enriquecido[release_year] & "</div>" &
\t\t\t            "<div style='font-size:11px;color:#F59E0B;font-weight:700;'>★ " & FORMAT(Fact_TMDB_Enriquecido[tmdb_rating], "0.0") & " (" & FORMAT(Fact_TMDB_Enriquecido[tmdb_votes], "#,##0") & " votos)</div>" &
\t\t\t            "<div style='font-size:10.5px;color:#10B981;font-weight:700;margin-top:2px;'>" & vRevM & "</div></div></div>",
\t\t\t            "",
\t\t\t            Fact_TMDB_Enriquecido[popularity], DESC
\t\t\t        ),
\t\t\t        Fact_Titulos[{flag_col}] = "Sí"
\t\t\t    )
\t\t\tRETURN
\t\t\tIF(
\t\t\t    IsOne,
\t\t\t    SingleView,
\t\t\t    "<div style='position:fixed;inset:0;width:100%;height:100%;box-sizing:border-box;background:#111827;border:1px solid #1F2937;border-radius:12px;padding:10px;font-family:Segoe UI,sans-serif;display:flex;flex-direction:column;overflow:hidden;'>" &
\t\t\t    "<div style='font-size:11px;font-weight:800;color:#F8FAFC;margin-bottom:6px;border-left:3px solid {accent};padding-left:8px;'>TOP 6 MÁS EXITOSAS · {title_str} (CLIC EN TABLA PARA FICHA GRANDE)</div>" &
\t\t\t    "<div style='display:grid;grid-template-columns:repeat(2,1fr);grid-template-rows:repeat(3,1fr);gap:6px;flex:1;min-height:0;'>" & Cards & "</div></div>"
\t\t\t)
\t\tdisplayFolder: 06. Storytelling Temático
\t\tlineageTag: {uid()}
"""

    extra_story_tmdl = (
        theme_measures_tmdl("Navidad", "es_navidad", "🎄 ESPECIAL NAVIDAD", "Picos estacionales Q4: alto engagement familiar recurrente cada diciembre.", "#EF4444") +
        theme_measures_tmdl("Terror", "es_terror", "👻 CINE DE TERROR", "El género con mejor ROI histórico: presupuestos moderados y alta taquilla.", "#A855F7") +
        theme_measures_tmdl("IA_Tech", "es_ia_tech", "🤖 IA & TECNOLOGÍA", "Nicho futurista en auge: alta calificación crítica y fuerte conversación digital.", "#38BDF8") +
        theme_measures_tmdl("Animadas", "es_animada_ninos", "🧸 ANIMADAS & NIÑOS", "Pilar de retención familiar: mayor volumen de visualizaciones repetidas.", "#F59E0B")
    )
    autor_tmdl_path = os.path.join(BASE_DIR, "scripts", "autor_jpv_measure.tmdl")
    autor_tmdl = ""
    if os.path.exists(autor_tmdl_path):
        autor_tmdl = open(autor_tmdl_path, encoding="utf-8").read()
        autor_tmdl = re.sub(r"lineageTag:\s*[0-9a-fA-F-]+", f"lineageTag: {uid()}", autor_tmdl)

    medidas_tmdl = medidas_tmdl.replace("\tcolumn Dummy", extra_story_tmdl + "\n" + autor_tmdl + "\n\tcolumn Dummy")
    write_text(os.path.join(tables_dir, "_Medidas.tmdl"), medidas_tmdl)

    # Relaciones limpias (Kimball Star Schema sin ambigüedad)
    rels = [
        ("Fact_Titulos.date_added", "Dim_Calendario.date", None),
        ("Fact_Titulos.cluster_id", "Dim_Clusters.cluster_id", None),
        ("Bridge_Genero.show_id", "Fact_Titulos.show_id", "bothDirections"),
        ("Bridge_Pais.show_id", "Fact_Titulos.show_id", "bothDirections"),
        ("Bridge_Director.show_id", "Fact_Titulos.show_id", "bothDirections"),
        ("Bridge_Elenco.show_id", "Fact_Titulos.show_id", "bothDirections"),
        ("Fact_Recomendaciones.show_id", "Fact_Titulos.show_id", None),
        ("Fact_TMDB_Enriquecido.show_id", "Fact_Titulos.show_id", "bothDirections"),
        ("Dim_Talento_TMDB.show_id", "Fact_Titulos.show_id", None),
    ]
    rel_lines = []
    for fcol, tcol, cross in rels:
        rel_lines.append(f"relationship {uid()}")
        rel_lines.append(f"\tfromColumn: {fcol}")
        rel_lines.append(f"\ttoColumn: {tcol}")
        if cross:
            rel_lines.append(f"\tcrossFilteringBehavior: {cross}")
        rel_lines.append("")
    write_text(os.path.join(def_dir, "relationships.tmdl"), "\n".join(rel_lines))


def col_proj(entity: str, prop: str) -> dict:
    return {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
        "active": True,
    }


def meas_proj(entity: str, prop: str) -> dict:
    return {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
        "active": True,
    }


def make_html_visual(name: str, x: int, y: int, w: int, h: int, measure_name: str, z: int) -> dict:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.5.0/schema.json",
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "htmlContent443BE3AD55E043BF878BED274D3A6855",
            "query": {
                "queryState": {
                    "content": {"projections": [meas_proj("_Medidas", measure_name)]}
                }
            },
            "objects": {
                "compatibility": [{"properties": {"legacyRendering": {"expr": {"Literal": {"Value": "true"}}}}}],
                "general": [{"properties": {}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
        },
    }


def make_visual(name: str, vtype: str, x: int, y: int, w: int, h: int, z: int, query_state: dict, title: str, extra_objects: dict | None = None, sort_def: dict | None = None) -> dict:
    query_obj = {"queryState": query_state}
    if sort_def:
        query_obj["sortDefinition"] = sort_def
    v = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.5.0/schema.json",
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": vtype,
            "query": query_obj,
            "visualContainerObjects": {
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#111827'"}}}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#1F2937'"}}}}}, "radius": {"expr": {"Literal": {"Value": "10D"}}}}}],
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}, "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#F8FAFC'"}}}}}, "fontSize": {"expr": {"Literal": {"Value": "11D"}}}}}],
            },
        },
    }
    if extra_objects:
        v["visual"]["objects"] = extra_objects
    return v


def make_inv_slicer(name: str, entity: str, prop: str, title: str, x: int, y: int, w: int, h: int, z: int) -> dict:
    """Segmentador listSlicer dropdown idéntico al estándar Inv_PBIP."""
    return make_visual(
        name, "listSlicer", x, y, w, h, z,
        {"Values": {"projections": [col_proj(entity, prop)]}},
        title,
        extra_objects={
            "data": [{"properties": {"dropdownMode": {"expr": {"Literal": {"Value": "true"}}}}}],
            "general": [{"properties": {"selfFilterEnabled": {"expr": {"Literal": {"Value": "true"}}}}}],
            "value": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "8.5D"}}}}}],
            "search": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "8.5D"}}}}}],
            "selectedOnly": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}}}}],
            "dropdownMenu": [{"properties": {"width": {"expr": {"Literal": {"Value": "220D"}}}}}],
        }
    )


def make_sidebar_nav(name: str, z: int) -> dict:
    """Menú lateral izquierdo compacto (pageNavigator vertical)."""
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.5.0/schema.json",
        "name": name,
        "position": {"x": 0, "y": 58, "z": z, "height": 662, "width": 148, "tabOrder": z},
        "visual": {
            "visualType": "pageNavigator",
            "objects": {
                "layout": [{"properties": {"orientation": {"expr": {"Literal": {"Value": "1D"}}}, "cellPadding": {"expr": {"Literal": {"Value": "3D"}}}}}],
                "text": [
                    {"properties": {"fontSize": {"expr": {"Literal": {"Value": "8.5D"}}}, "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#CBD5E1'"}}}}}}, "selector": {"id": "default"}},
                    {"properties": {"fontSize": {"expr": {"Literal": {"Value": "8.5D"}}}, "bold": {"expr": {"Literal": {"Value": "true"}}}, "fontColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}}}, "selector": {"id": "selected"}},
                ],
                "fill": [
                    {"properties": {"fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#111827'"}}}}}}, "selector": {"id": "default"}},
                    {"properties": {"fillColor": {"solid": {"color": {"expr": {"Literal": {"Value": "'#E50914'"}}}}}}, "selector": {"id": "selected"}},
                ],
                "outline": [
                    {"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}, "selector": {"id": "default"}},
                ],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#0D1321'"}}}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#1F2937'"}}}}}}}],
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
        },
    }


def add_page_chrome(vdir: str, suffix: str):
    write_json(os.path.join(vdir, f"v_brand_{suffix}", "visual.json"), make_html_visual(f"v_brand_{suffix}", 0, 0, 148, 58, "HTML_Sidebar_Brand", 50))
    write_json(os.path.join(vdir, f"v_nav_{suffix}", "visual.json"), make_sidebar_nav(f"v_nav_{suffix}", 60))
    write_json(os.path.join(vdir, f"v_header_{suffix}", "visual.json"), make_html_visual(f"v_header_{suffix}", 148, 0, 1132, 58, "HTML_Header_Ejecutivo", 100))


def build_report():
    def_dir = os.path.join(RP_DIR, "definition")
    pages_dir = os.path.join(def_dir, "pages")
    res_dir = os.path.join(RP_DIR, "StaticResources", "SharedResources", "BaseThemes")

    write_json(os.path.join(RP_DIR, ".platform"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": PROJ_NAME},
        "config": {"version": "2.0", "logicalId": uid()},
    })

    write_json(os.path.join(RP_DIR, "definition.pbir"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{PROJ_NAME}.SemanticModel"}},
    })

    theme = {
        "name": "NetflixExecutiveDark2026",
        "dataColors": ["#E50914", "#38BDF8", "#F59E0B", "#10B981", "#A855F7", "#EC4899", "#6366F1", "#14B8A6"],
        "background": "#0B0F19",
        "foreground": "#F8FAFC",
        "tableAccent": "#E50914",
        "visualStyles": {
            "*": {
                "*": {
                    "background": [{"color": {"solid": {"color": "#111827"}}, "transparency": 0}],
                    "border": [{"color": {"solid": {"color": "#1F2937"}}, "show": True, "radius": 10}],
                }
            },
            "page": {
                "*": {
                    "background": [{"color": {"solid": {"color": "#0B0F19"}}, "transparency": 0}],
                    "outspace": [{"color": {"solid": {"color": "#070A12"}}}],
                }
            },
        },
    }
    write_json(os.path.join(res_dir, "NetflixExecutiveDark2026.json"), theme)

    write_json(os.path.join(def_dir, "version.json"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
        "version": "2.0.0",
    })

    res_pkgs = [
        {
            "name": "SharedResources",
            "type": "SharedResources",
            "items": [{"name": "NetflixExecutiveDark2026", "path": "BaseThemes/NetflixExecutiveDark2026.json", "type": "BaseTheme"}],
        }
    ]
    inv_reg_path = os.path.join(BASE_DIR, "scripts", "inv_reg_pkgs.json")
    if os.path.exists(inv_reg_path):
        res_pkgs.extend(json.load(open(inv_reg_path, encoding="utf-8")))

    write_json(os.path.join(def_dir, "report.json"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/1.2.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "NetflixExecutiveDark2026", "reportVersionAtImport": "5.59", "type": "SharedResources"}
        },
        "publicCustomVisuals": ["htmlContent443BE3AD55E043BF878BED274D3A6855"],
        "resourcePackages": res_pkgs,
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True},
    })

    pages_meta = [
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
    write_json(os.path.join(pages_dir, "pages.json"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [p[0] for p in pages_meta],
        "activePageName": pages_meta[0][0],
    })

    page_theme_filter = {
        "p6_navidad": "es_navidad",
        "p7_terror": "es_terror",
        "p8_ia_tech": "es_ia_tech",
        "p9_animadas": "es_animada_ninos",
    }
    for pid, pname in pages_meta:
        page_obj = {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.3.0/schema.json",
            "name": pid,
            "displayName": pname,
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
        }
        if pid in page_theme_filter:
            fcol = page_theme_filter[pid]
            page_obj["filterConfig"] = {
                "filters": [{
                    "name": f"flt_{pid}",
                    "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Fact_Titulos"}}, "Property": fcol}},
                    "type": "Categorical",
                    "filter": {
                        "Version": 2,
                        "From": [{"Name": "f", "Entity": "Fact_Titulos", "Type": 0}],
                        "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": fcol}}], "Values": [[{"Literal": {"Value": "'Sí'"}}]]}}}],
                    },
                }]
            }
        write_json(os.path.join(pages_dir, pid, "page.json"), page_obj)

    sort_by_titles_desc = {
        "sort": [{
            "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": "Total Títulos"}},
            "direction": "Descending",
        }],
        "isDefaultSort": True,
    }
    sort_by_year_asc = {
        "sort": [{
            "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Dim_Calendario"}}, "Property": "year"}},
            "direction": "Ascending",
        }],
        "isDefaultSort": True,
    }

    # --- PÁGINA 1: RESUMEN EJECUTIVO ---
    p1_v = os.path.join(pages_dir, "p1_resumen", "visuals")
    add_page_chrome(p1_v, "p1")
    write_json(os.path.join(p1_v, "v_s1_tipo", "visual.json"), make_inv_slicer("v_s1_tipo", "Fact_Titulos", "type", "Tipo", 158, 64, 268, 52, 150))
    write_json(os.path.join(p1_v, "v_s1_aud", "visual.json"), make_inv_slicer("v_s1_aud", "Fact_Titulos", "audience_segment", "Audiencia", 436, 64, 268, 52, 160))
    write_json(os.path.join(p1_v, "v_s1_anio", "visual.json"), make_inv_slicer("v_s1_anio", "Dim_Calendario", "year", "Año Ingreso", 714, 64, 268, 52, 170))
    write_json(os.path.join(p1_v, "v_s1_pais", "visual.json"), make_inv_slicer("v_s1_pais", "Bridge_Pais", "country", "País", 992, 64, 276, 52, 180))
    write_json(os.path.join(p1_v, "v_kpi", "visual.json"), make_html_visual("v_kpi", 158, 122, 1110, 96, "HTML_KPI_Board_1x5", 200))
    write_json(os.path.join(p1_v, "v_trend", "visual.json"), make_visual(
        "v_trend", "lineChart", 158, 226, 548, 236, 300,
        {"Category": {"projections": [col_proj("Dim_Calendario", "year")]},
         "Series": {"projections": [col_proj("Fact_Titulos", "type")]},
         "Y": {"projections": [meas_proj("_Medidas", "Total Títulos")]}},
        "Evolución Anual de Incorporaciones (Películas vs. Series)",
        sort_def=sort_by_year_asc
    ))
    write_json(os.path.join(p1_v, "v_genre", "visual.json"), make_visual(
        "v_genre", "clusteredBarChart", 718, 226, 550, 236, 400,
        {"Category": {"projections": [col_proj("Bridge_Genero", "genre")]},
         "Y": {"projections": [meas_proj("_Medidas", "Total Títulos")]}},
        "Top Géneros del Catálogo",
        sort_def=sort_by_titles_desc
    ))
    write_json(os.path.join(p1_v, "v_aud", "visual.json"), make_visual(
        "v_aud", "donutChart", 158, 472, 370, 236, 500,
        {"Category": {"projections": [col_proj("Fact_Titulos", "audience_segment")]},
         "Y": {"projections": [meas_proj("_Medidas", "Total Títulos")]}},
        "Distribución por Audiencia",
        sort_def=sort_by_titles_desc
    ))
    write_json(os.path.join(p1_v, "v_country", "visual.json"), make_visual(
        "v_country", "clusteredBarChart", 540, 472, 728, 236, 600,
        {"Category": {"projections": [col_proj("Bridge_Pais", "country")]},
         "Y": {"projections": [meas_proj("_Medidas", "Total Títulos")]}},
        "Top Países Productores",
        sort_def=sort_by_titles_desc
    ))

    # --- PÁGINA 2: CIENCIA DE DATOS & NLP ---
    p2_v = os.path.join(pages_dir, "p2_ciencia_datos", "visuals")
    add_page_chrome(p2_v, "p2")
    write_json(os.path.join(p2_v, "v_s2_clust", "visual.json"), make_inv_slicer("v_s2_clust", "Dim_Clusters", "cluster_name", "Cluster ML", 158, 64, 362, 52, 150))
    write_json(os.path.join(p2_v, "v_s2_tone", "visual.json"), make_inv_slicer("v_s2_tone", "Fact_Titulos", "tone_label", "Tono Sinopsis", 532, 64, 362, 52, 160))
    write_json(os.path.join(p2_v, "v_s2_tipo", "visual.json"), make_inv_slicer("v_s2_tipo", "Fact_Titulos", "type", "Tipo", 906, 64, 362, 52, 170))
    write_json(os.path.join(p2_v, "v_scatter", "visual.json"), make_visual(
        "v_scatter", "scatterChart", 158, 124, 650, 356, 200,
        {"Category": {"projections": [col_proj("Fact_Titulos", "primary_genre")]},
         "Series": {"projections": [col_proj("Dim_Clusters", "cluster_name")]},
         "X": {"projections": [meas_proj("_Medidas", "SVD X Promedio")]},
         "Y": {"projections": [meas_proj("_Medidas", "SVD Y Promedio")]},
         "Size": {"projections": [meas_proj("_Medidas", "Total Títulos")]}},
        "Mapa Semántico 2D de Clusters NLP (TruncatedSVD + K-Means)"
    ))
    write_json(os.path.join(p2_v, "v_clusters_html", "visual.json"), make_html_visual("v_clusters_html", 820, 124, 448, 584, "HTML_Cluster_Insights", 300))
    write_json(os.path.join(p2_v, "v_tone", "visual.json"), make_visual(
        "v_tone", "clusteredBarChart", 158, 490, 650, 218, 400,
        {"Category": {"projections": [col_proj("Fact_Titulos", "tone_label")]},
         "Y": {"projections": [meas_proj("_Medidas", "Total Títulos")]}},
        "Análisis de Tono / Sentimiento de Sinopsis",
        sort_def=sort_by_titles_desc
    ))

    # --- PÁGINA 3: MOTOR RECOMENDADOR IA ---
    p3_v = os.path.join(pages_dir, "p3_recomendador", "visuals")
    add_page_chrome(p3_v, "p3")
    write_json(os.path.join(p3_v, "v_slicer_title", "visual.json"), make_inv_slicer("v_slicer_title", "Fact_Titulos", "title", "Buscar Película o Serie", 158, 64, 366, 52, 150))
    write_json(os.path.join(p3_v, "v_s3_tipo", "visual.json"), make_inv_slicer("v_s3_tipo", "Fact_Titulos", "type", "Tipo", 536, 64, 360, 52, 160))
    write_json(os.path.join(p3_v, "v_s3_clust", "visual.json"), make_inv_slicer("v_s3_clust", "Dim_Clusters", "cluster_name", "Cluster ML", 908, 64, 360, 52, 170))
    sort_by_tmdb_desc = {
        "sort": [{
            "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": "Rating TMDb Promedio"}},
            "direction": "Descending",
        }],
        "isDefaultSort": True,
    }
    write_json(os.path.join(p3_v, "v_table_cat", "visual.json"), make_visual(
        "v_table_cat", "tableEx", 158, 124, 366, 584, 300,
        {"Values": {"projections": [
            col_proj("Fact_Titulos", "title"),
            col_proj("Fact_Titulos", "type"),
            col_proj("Fact_Titulos", "release_year"),
            meas_proj("_Medidas", "Rating TMDb Promedio"),
        ]}},
        "Catálogo (Ordenado por Rating TMDb con Portadas HD)",
        sort_def=sort_by_tmdb_desc
    ))
    write_json(os.path.join(p3_v, "v_rec_html", "visual.json"), make_html_visual("v_rec_html", 536, 124, 732, 584, "HTML_Recomendador_Interactivo", 400))

    # --- PÁGINA 4: FINANZAS & TAQUILLA TMDb ---
    sort_by_rev_desc = {
        "sort": [{
            "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": "Taquilla Total USD"}},
            "direction": "Descending",
        }],
        "isDefaultSort": True,
    }
    p4_v = os.path.join(pages_dir, "p4_finanzas_tmdb", "visuals")
    add_page_chrome(p4_v, "p4")
    write_json(os.path.join(p4_v, "v_s4_prod", "visual.json"), make_inv_slicer("v_s4_prod", "Fact_TMDB_Enriquecido", "production_company", "Productora", 158, 64, 362, 52, 150))
    write_json(os.path.join(p4_v, "v_s4_lang", "visual.json"), make_inv_slicer("v_s4_lang", "Fact_TMDB_Enriquecido", "original_language", "Idioma Original", 532, 64, 362, 52, 160))
    write_json(os.path.join(p4_v, "v_s4_anio", "visual.json"), make_inv_slicer("v_s4_anio", "Fact_TMDB_Enriquecido", "release_year", "Año Estreno", 906, 64, 362, 52, 170))
    write_json(os.path.join(p4_v, "v_kpi_fin", "visual.json"), make_html_visual("v_kpi_fin", 158, 122, 1110, 96, "HTML_KPI_Finanzas_1x4", 200))
    write_json(os.path.join(p4_v, "v_prod_rev", "visual.json"), make_visual(
        "v_prod_rev", "clusteredBarChart", 158, 226, 540, 236, 300,
        {"Category": {"projections": [col_proj("Fact_TMDB_Enriquecido", "production_company")]},
         "Y": {"projections": [meas_proj("_Medidas", "Taquilla Total USD")]}},
        "Top Productoras por Taquilla Global (USD)",
        sort_def=sort_by_rev_desc
    ))
    write_json(os.path.join(p4_v, "v_bud_rev", "visual.json"), make_visual(
        "v_bud_rev", "scatterChart", 158, 472, 540, 236, 400,
        {"Category": {"projections": [col_proj("Fact_TMDB_Enriquecido", "title")]},
         "X": {"projections": [meas_proj("_Medidas", "Presupuesto Total USD")]},
         "Y": {"projections": [meas_proj("_Medidas", "Taquilla Total USD")]}},
        "Presupuesto vs. Taquilla (Rentabilidad Box Office)"
    ))
    write_json(os.path.join(p4_v, "v_posters_top", "visual.json"), make_html_visual("v_posters_top", 710, 226, 558, 482, "HTML_Top_Taquilla_Posters", 500))

    # --- PÁGINA 5: ELENCO, PERSONAJES & PORTADAS HD ---
    p5_v = os.path.join(pages_dir, "p5_elenco_fotos", "visuals")
    add_page_chrome(p5_v, "p5")
    write_json(os.path.join(p5_v, "v_slicer_tmdb", "visual.json"), make_inv_slicer("v_slicer_tmdb", "Fact_TMDB_Enriquecido", "title", "Buscar Título TMDb", 158, 64, 356, 52, 150))
    write_json(os.path.join(p5_v, "v_s5_tipo", "visual.json"), make_inv_slicer("v_s5_tipo", "Fact_Titulos", "type", "Tipo (Película / Serie)", 526, 64, 366, 52, 160))
    write_json(os.path.join(p5_v, "v_s5_taq", "visual.json"), make_inv_slicer("v_s5_taq", "Fact_Titulos", "tiene_taquilla", "¿Tiene Taquilla Cine?", 904, 64, 364, 52, 170))
    sort_by_tmdb_col_desc = {
        "sort": [{
            "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Fact_TMDB_Enriquecido"}}, "Property": "tmdb_rating"}},
            "direction": "Descending",
        }],
        "isDefaultSort": True,
    }
    write_json(os.path.join(p5_v, "v_table_tmdb", "visual.json"), make_visual(
        "v_table_tmdb", "tableEx", 158, 124, 356, 584, 300,
        {"Values": {"projections": [
            col_proj("Fact_TMDB_Enriquecido", "title"),
            col_proj("Fact_TMDB_Enriquecido", "release_year"),
            col_proj("Fact_TMDB_Enriquecido", "tmdb_rating"),
        ]}},
        "Catálogo TMDb (Ordenado por Rating ↓)",
        sort_def=sort_by_tmdb_col_desc
    ))
    write_json(os.path.join(p5_v, "v_elenco_html", "visual.json"), make_html_visual("v_elenco_html", 526, 124, 742, 584, "HTML_Ficha_Elenco_Fotos", 400))

    # --- PÁGINAS 6 A 9: STORYTELLING TEMÁTICO (NAVIDAD, TERROR, IA & TECH, ANIMADAS) ---
    story_pages = [
        ("p6_navidad", "p6", "Navidad", "es_navidad", "Navidad"),
        ("p7_terror", "p7", "Terror", "es_terror", "Terror"),
        ("p8_ia_tech", "p8", "IA_Tech", "es_ia_tech", "IA & Tecnología"),
        ("p9_animadas", "p9", "Animadas", "es_animada_ninos", "Animadas & Niños"),
    ]
    for pid, suf, msuf, fcol, label in story_pages:
        pv = os.path.join(pages_dir, pid, "visuals")
        add_page_chrome(pv, suf)
        write_json(os.path.join(pv, f"v_s1_{suf}", "visual.json"), make_inv_slicer(f"v_s1_{suf}", "Fact_Titulos", "type", "Tipo (Película / Serie)", 158, 64, 362, 50, 120))
        write_json(os.path.join(pv, f"v_s2_{suf}", "visual.json"), make_inv_slicer(f"v_s2_{suf}", "Fact_Titulos", "release_year", "Año Estreno", 532, 64, 362, 50, 130))
        write_json(os.path.join(pv, f"v_s3_{suf}", "visual.json"), make_inv_slicer(f"v_s3_{suf}", "Bridge_Pais", "country", "País", 906, 64, 362, 50, 140))
        write_json(os.path.join(pv, f"v_story_{suf}", "visual.json"), make_html_visual(f"v_story_{suf}", 158, 120, 1110, 88, f"HTML_Story_{msuf}", 150))
        write_json(os.path.join(pv, f"v_tbl_{suf}", "visual.json"), make_visual(
            f"v_tbl_{suf}", "tableEx", 158, 216, 540, 236, 200,
            {"Values": {"projections": [
                col_proj("Fact_Titulos", "title"),
                col_proj("Fact_Titulos", "type"),
                col_proj("Fact_Titulos", "release_year"),
                meas_proj("_Medidas", "Rating TMDb Promedio"),
                meas_proj("_Medidas", "Taquilla Total USD"),
            ]}},
            f"Catálogo Destacado — {label} (Ordenado por Rating ↓)",
            sort_def=sort_by_tmdb_desc
        ))
        write_json(os.path.join(pv, f"v_trend_{suf}", "visual.json"), make_visual(
            f"v_trend_{suf}", "lineChart", 158, 462, 540, 246, 300,
            {"Category": {"projections": [col_proj("Fact_Titulos", "release_year")]},
             "Y": {"projections": [meas_proj("_Medidas", "Total Títulos")]}},
            f"Evolución de Estrenos — {label}",
            sort_def=sort_by_year_asc
        ))
        write_json(os.path.join(pv, f"v_top6_{suf}", "visual.json"), make_html_visual(f"v_top6_{suf}", 710, 216, 558, 492, f"HTML_Top6_{msuf}", 400))

    # --- PÁGINA 10: HALLAZGOS, CONCLUSIONES Y TOMA DE DECISIONES ---
    p10_v = os.path.join(pages_dir, "p10_hallazgos", "visuals")
    add_page_chrome(p10_v, "p10")
    write_json(os.path.join(p10_v, "v_hallazgos", "visual.json"), make_html_visual("v_hallazgos", 158, 66, 1110, 642, "HTML_Hallazgos_Decisiones", 200))

    # --- PÁGINA 11: AUTOR OFICIAL (100% IDÉNTICA A Inv_PBIP + LOGOS SOCIALES HD) ---
    p11_v = os.path.join(pages_dir, "p11_autor", "visuals")
    add_page_chrome(p11_v, "p11")
    write_json(os.path.join(p11_v, "v_autor", "visual.json"), make_html_visual("v_autor", 158, 66, 1110, 520, "HTML_Pagina_Autor_JPV", 200))
    inv_autor_v = r"C:\Users\User\Desktop\CARPETA DE TRABAJO DE ANTIGRAVITY CLI-JPV\DASHBOARD GESTION DE ALMACEN E INVENTARIOS\Inv_PBIP\Inv.Report\definition\pages\pag_autor\visuals"
    for img_id in ["5bad60690aed07aeb16a", "a942c6ca724920a88040", "6ea717ed83c0ed95b49a", "d8509945cd709e1690c5", "b760f05e1820c2c0400e"]:
        src_vj = os.path.join(inv_autor_v, img_id, "visual.json")
        if os.path.exists(src_vj):
            os.makedirs(os.path.join(p11_v, img_id), exist_ok=True)
            shutil.copy2(src_vj, os.path.join(p11_v, img_id, "visual.json"))

    # Archivo raíz .pbip
    write_json(os.path.join(PBIP_ROOT, f"{PROJ_NAME}.pbip"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{PROJ_NAME}.Report"}}],
        "settings": {"enableAutoRecovery": True},
    })


if __name__ == "__main__":
    build_semantic_model()
    build_report()
    print(f"Proyecto PBIP generado en: {os.path.join(PBIP_ROOT, PROJ_NAME + '.pbip')}")
