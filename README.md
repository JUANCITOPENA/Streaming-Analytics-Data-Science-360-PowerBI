<div align="center">

<img src="docs/images/00_portada_3d_hd.jpg" alt="Portada Streaming Analytics & Data Science 360" width="100%" style="border-radius: 12px;" />

# 🎬 Streaming Analytics & Data Science 360° — TMDb Pro

### 🚀 Plataforma Ejecutiva End-to-End de Análisis de Datos, Ciencia de Datos (NLP/ML), API TMDb & Power BI (`PBIP` / `PBIR` / `TMDL` / `DAX` / `HTML Content`)

[![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%7C%20PBIR%20%7C%20TMDL-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Python ML](https://img.shields.io/badge/Python%20ML-TF--IDF%20%7C%20K--Means%20%7C%20SVD-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://scikit-learn.org/)
[![TMDb API](https://img.shields.io/badge/TMDb%20API%20v3-97.1%25%20Cobertura%20(8,551)-01B4E4?style=for-the-badge&logo=themoviedatabase&logoColor=white)](https://www.themoviedb.org/)
[![DAX](https://img.shields.io/badge/DAX-50%20Medidas%20Profesionales-00ACC1?style=for-the-badge)](#)
[![UI/UX](https://img.shields.io/badge/UI%2FUX-12%20Páginas%20%2B%2010%20Tooltips%20HTML%2FSVG-E50914?style=for-the-badge&logo=html5&logoColor=white)](#)
[![Zero Frown](https://img.shields.io/badge/QA%20Gate-Zero--Frown%200%20Errores-10B981?style=for-the-badge)](#)

</div>

---

## 📖 1. Caso de Portafolio: Data Analytics & Data Science Aplicado al Streaming Global

> **Perfil del Proyecto:** Solución analítica y de Ciencia de Datos **End-to-End** que integra el catálogo global de **Netflix (8,807 títulos de Kaggle)**, enriquecimiento masivo mediante **TMDb API v3 (8,551 títulos · 97.1% cobertura)**, **Machine Learning / NLP en Python** (*Clustering K-Means, TruncatedSVD 2D y Motor Recomendador por Similitud de Coseno*) y un **Dashboard Ejecutivo en Power BI (`PBIP/PBIR/TMDL`)** con **12 páginas interactivas, 10 Tooltips panorámicos HTML/SVG, 8,477 portadas HD y 53,592 créditos con fotos reales**.

### 🚨 1.1 El Problema de Negocio
En plataformas OTT y estudios de contenido, las decisiones de adquisición, producción y retención suelen fallar por cuatro puntos ciegos:
1. **Catálogos masivos sin segmentación semántica real:** los géneros tradicionales son demasiado amplios para detectar nichos emergentes (ej. *IA & Tech*, *Terror de alto ROI*, *Estacionales Q4*).
2. **Fatiga de decisión del usuario:** sin motores de recomendación semántica (*content-based NLP*), los usuarios abandonan en los primeros 90 segundos.
3. **Ceguera financiera Box Office vs. Streaming:** los datasets públicos de catálogos no incluyen presupuesto, taquilla (`revenue`), ROI ni calificaciones globales de audiencia.
4. **Dashboards planos sin contexto visual:** tablas de texto sin portadas HD, sin rostros de elenco/directores y con métricas `N/D` que rompen la experiencia ejecutiva.

### 💡 1.2 Solución End-to-End Implementada
| Capa | Tecnología | Entregable / Logro Clave |
| :--- | :--- | :--- |
| **📥 Ingesta & API** | Python + TMDb API v3 (Rate Limiter `16 req/s` + Caché JSON) | **8,551 títulos enriquecidos (`97.1%`)**, **8,477 portadas HD**, **1,815 taquillas reales** y **53,592 créditos con fotos** en `19.5 min` con **0 bloqueos**. |
| **🧠 Ciencia de Datos** | `Scikit-Learn` (`TF-IDF`, `MiniBatchKMeans`, `TruncatedSVD`, `Cosine Similarity`) | **8 Clusters Semánticos NLP**, coordenadas 2D SVD, análisis de tono de sinopsis y **44,035 recomendaciones Top-5** (`51.87%` Match Top-1 promedio). |
| **⭐ Modelado Kimball** | Power BI `TMDL` (12 tablas + Excel Maestro `Streaming_Master_DB.xlsx`) | Esquema en Estrella + 4 tablas puente (`Género`, `País`, `Director`, `Elenco`) sin ciclos ambiguos ni auto-filtrado. |
| **🎨 UI/UX Ejecutiva** | Power BI `PBIR` + `50 Medidas DAX` + `HTML Content` | **12 páginas sin scroll** + **10 Tooltips Panorámicos HTML/SVG** (`780×500` y `860×520`) + botón universal **`🧹 Limpiar Filtros`**. |

---

## 🏗️ 2. Arquitectura Técnica End-to-End

```mermaid
flowchart LR
    A["📂 Kaggle Dataset\nnetflix_titles.csv\n(8,807 títulos)"] --> B["🐍 pipeline_ds.py\nLimpieza + TF-IDF\nK-Means (8) + SVD 2D\nCosine Similarity Top-5"]
    B --> C["⭐ Modelo Estrella CSV\ndata/model_star/\n(Fact + Dims + Bridges)"]
    D["🌐 TMDb API v3\nRate Limiter 16 req/s\n.env Zero Trust"] --> E["🐍 enrich_tmdb_full.py\nCaché tmdb_cache.json\nCheckpoints c/250"]
    E --> C
    E --> F["📊 Excel Maestro\nStreaming_Master_DB.xlsx\n(Respaldo 3 hojas)"]
    C --> G["⚡ Power BI PBIP/TMDL\n12 Tablas · 50 Medidas\n12 Páginas + 10 Tooltips"]
    G --> H["🛡️ Zero-Frown Gate\nvalidar_tmdl_pbip_global.py\n(0 Errores Verificados)"]
```

---

## 🗄️ 3. Modelo Semántico (12 Tablas & 50 Medidas DAX)

### 3.1 Tablas del Modelo Estrella (`data/model_star/`)
| Tabla | Filas | Rol en el Modelo | Relación Principal |
| :--- | :---: | :--- | :--- |
| **`Fact_Titulos`** | `8,807` | Hechos principal + Clusters ML + SVD + Flags temáticos (`33` cols) | Centro del Estrella (`show_id`) |
| **`Fact_TMDB_Enriquecido`** | `8,551` | Portadas HD, Presupuesto, Taquilla, ROI, Rating TMDb, Productora | `Fact_TMDB_Enriquecido[show_id] ↔ Fact_Titulos[show_id]` |
| **`Dim_Talento_TMDB`** | `53,592` | Actores, Personajes, Directores y Productores con fotos HD | `Dim_Talento_TMDB[show_id] → Fact_Titulos[show_id]` (Única) |
| **`Fact_Recomendaciones`** | `44,035` | Top 5 títulos más similares por `show_id` (`similarity_score`) | `Fact_Recomendaciones[show_id] → Fact_Titulos[show_id]` (Única) |
| **`Dim_Calendario`** | `5,017` | Calendario continuo para análisis temporal YoY | `Dim_Calendario[date] → Fact_Titulos[date_added]` |
| **`Dim_Clusters`** | `8` | Catálogo de los 8 segmentos semánticos NLP + Top Keywords | `Dim_Clusters[cluster_id] → Fact_Titulos[cluster_id]` |
| **`Bridge_Genero`** | `19,323` | Tabla puente de géneros multivaluados | `Bridge_Genero[show_id] ↔ Fact_Titulos[show_id]` |
| **`Bridge_Pais`** | `10,012` | Tabla puente de países productores | `Bridge_Pais[show_id] ↔ Fact_Titulos[show_id]` |
| **`Bridge_Director`** | `6,978` | Tabla puente de directores | `Bridge_Director[show_id] ↔ Fact_Titulos[show_id]` |
| **`Bridge_Elenco`** | `35,125` | Tabla puente de elenco principal (Top 5) | `Bridge_Elenco[show_id] ↔ Fact_Titulos[show_id]` |
| **`Dim_Perfiles`** | `2` | Perfiles de usuario y avatares | Tabla auxiliar |
| **`_Medidas`** | `50 medidas` | Contenedor organizado en 7 carpetas DAX y HTML/SVG | Tabla de medidas dedicada |

### 3.2 Carpetas de Medidas DAX (`_Medidas.tmdl`)
* **01. KPIs Catálogo:** `Total Títulos`, `Total Películas`, `Total Series`, `% Películas`, `% Series`, `Países Activos`.
* **02. Contenido y Adquisición:** `Duración Promedio Min`, `Temporadas Promedio`, `Lag Adquisición Promedio`, `% Estrenos Mismo Año`, `Títulos Año Anterior`, `Crecimiento YoY %`.
* **03. Ciencia de Datos ML:** `Similitud Top1 Promedio`, `SVD X Promedio`, `SVD Y Promedio`.
* **04. Visuales HTML:** `HTML_Portada_Hero`, `HTML_Sidebar_Brand`, `HTML_Header_Ejecutivo`, `HTML_KPI_Board_1x5`, `HTML_KPI_Finanzas_1x4`, `HTML_Top_Taquilla_Posters`, `HTML_Ficha_Elenco_Fotos`, `HTML_Recomendador_Interactivo`, `HTML_Cluster_Insights`, `HTML_Hallazgos_Decisiones`, `HTML_Pagina_Autor_JPV`.
* **05. Finanzas TMDb:** `Presupuesto Total USD`, `Taquilla Total USD`, `Utilidad Neta USD`, `ROI Promedio %`, `Rating TMDb Promedio`.
* **06. Storytelling Temático:** `HTML_Story_Navidad`, `HTML_Top6_Navidad`, `HTML_Story_Terror`, `HTML_Top6_Terror`, `HTML_Story_IA_Tech`, `HTML_Top6_IA_Tech`, `HTML_Story_Animadas`, `HTML_Top6_Animadas`.
* **07. Tooltips HTML:** `HTML_TT_01` a `HTML_TT_10`.

---

## 🖥️ 4. Manual Visual Página por Página (12 Páginas Interactivas)

Todas las páginas operativas cuentan con:
* **Menú lateral izquierdo compacto (`148 px`):** alineado a la izquierda, iconos + nombres cortos, estado activo en **Netflix Red `#E50914`** y hover de alto contraste (`#1E293B` + borde `#38BDF8`).
* **Barra superior ejecutiva:** título del proyecto + botón universal **`🧹 Limpiar Filtros` (`ClearAllSlicers`)** + identidad y foto oficial del autor.
* **Segmentadores `listSlicer` dropdown** con búsqueda integrada (`selfFilterEnabled: true`).

---

### 🏠 Página 0 — Portada Ejecutiva (`p0_portada`)
<div align="center">
  <img src="docs/images/01_portada_botones.jpg" alt="Portada Ejecutiva con 11 Botones de Navegación" width="100%" style="border-radius: 10px;" />
</div>

* **Qué incluye:** Fondo 3D Editorial HD (`portada_streaming_360.jpg`), Hero HTML con 4 badges clave (`8,807 Títulos`, `8,477 Portadas HD`, `97.1% Cobertura TMDb`, `53.5K Créditos HD`) y **11 botones nativos `actionButton`** con navegación directa (`PageNavigation`) a cada sección del reporte.

---

### 📊 Página 1 — Resumen Ejecutivo (`p1_resumen`)
* **Filtros:** `Tipo`, `Audiencia`, `Año Ingreso`, `País`.
* **Visuales:** Tablero KPI HTML `1×5` (`Catálogo Total`, `Mix Películas/Series`, `Duración Media Cine`, `Lag de Adquisición`, `Match NLP Top-1`) + **Evolución Anual** (`lineChart`), **Top Géneros** (`clusteredBarChart` ↓), **Distribución por Audiencia** (`donutChart` ↓) y **Top Países Productores** (`clusteredBarChart` ↓).

---

### 🧠 Página 2 — Ciencia de Datos & NLP (`p2_ciencia_datos`)
<div align="center">
  <img src="docs/images/02_nlp_ml_clusters.jpg" alt="Página Ciencia de Datos & NLP — Clusters K-Means 2D" width="100%" style="border-radius: 10px;" />
</div>

* **Filtros:** `Cluster ML`, `Tono Sinopsis`, `Tipo`.
* **Visuales:** **Mapa Semántico 2D (`scatterChart`)** proyectando los 8 clusters (`C1: Acción`, `C2: Series Crimen`, `C3: Cine Indie`, `C4: Terror`, `C5: Dramas`, `C6: Kids & TV`, `C7: Documentales`, `C8: Stand-Up`) mediante `SVD X/Y Promedio` + **Panel HTML de Keywords por Cluster** + **Análisis de Tono de Sinopsis** (`Drama/Equilibrado`, `Ligero/Positivo`, `Oscuro/Tenso`).

---

### 🤖 Página 3 — Motor Recomendador IA (`p3_recomendador`)
* **Filtros:** `Buscar Película o Serie`, `Tipo`, `Cluster ML`.
* **Cómo funciona:** Haz clic en cualquier fila de la tabla izquierda (ordenada por `Rating TMDb ↓`) y el panel derecho HTML muestra en vivo su **portada HD grande**, 4 KPIs, **fotos circulares del elenco** y el **Top 5 de títulos más similares** calculados con `TF-IDF + Cosine Similarity` con barras de `% Match` y mini-portadas.

---

### 💰 Página 4 — Finanzas & Taquilla TMDb (`p4_finanzas_tmdb`)
* **Filtros:** `Productora`, `Idioma Original`, `Año Estreno`.
* **Visuales:** Tablero KPI financiero HTML `1×4` (`Presupuesto Total`, `Taquilla Global`, `Utilidad Neta & ROI`, `Rating TMDb`) + **Top Productoras por Taquilla** (`clusteredBarChart` ↓) + **Dispersión Presupuesto vs. Taquilla** (`scatterChart`) + **Galería HTML Top 6 Películas más Taquilleras con portadas HD**.

---

### 🎬 Página 5 — Elenco & Portadas HD (`p5_elenco_fotos`)
* **Filtros:** `Buscar Título TMDb`, `Tipo (Película / Serie)`, `¿Tiene Taquilla Cine?`.
* **Inteligencia Cero `N/D`:** Por defecto abre automáticamente con la película #1 de mayor Rating TMDb con Box Office real; si cambias a `TV Show` (Series) o a un Original de Netflix sin taquilla, las tarjetas KPI se adaptan automáticamente a `Duración/Formato`, `Popularidad TMDb` y `Audiencia/Tono`. Muestra **portada gigante**, **Dirección & Producción** y **5 tarjetas de Elenco & Personajes con fotos HD**.

---

### 🎄👻🤖🧸 Páginas 6 a 9 — Storytelling Temático Especializado
| Página | Temática | Volumen Real | Contenido Interactivo |
| :--- | :--- | :---: | :--- |
| **Página 6** | **`🎄 Navidad`** | `155` títulos | 3 slicers + Banner Storytelling KPIs + Tabla destacada + Evolución + Galería Top 6 Portadas HD |
| **Página 7** | **`👻 Terror`** | `487` títulos | 3 slicers + Banner Storytelling (foco ROI) + Tabla destacada + Evolución + Galería Top 6 Portadas HD |
| **Página 8** | **`🤖 IA & Tech`** | `159` títulos | 3 slicers + Banner Storytelling + Tabla destacada + Evolución + Galería Top 6 Portadas HD |
| **Página 9** | **`🧸 Animadas`** | `1,413` títulos | 3 slicers + Banner Storytelling + Tabla destacada + Evolución + Galería Top 6 Portadas HD |

> 💡 **Interacción Inteligente en Páginas 6 a 9:** Por defecto muestran la galería **Top 6 con Portadas HD**; al hacer clic en cualquier fila de la tabla, el panel derecho se transforma automáticamente en una **Ficha Grande Centrada** con portada ampliada, KPIs, sinopsis y fotos del elenco sin scroll.

---

### 🎯 Página 10 — Hallazgos, Conclusiones & Toma de Decisiones (`p10_hallazgos`)
* Panel ejecutivo de **4 cuadrantes con badges semánticos de color** (`verde`, `cyan`, `ámbar`, `rojo coral`):
  1. *Hallazgos Clave del Catálogo (`8,807` títulos)*
  2. *Conclusiones de Ciencia de Datos & Box Office*
  3. *Toma de Decisiones Estratégicas (Q4 Navidad, Alto ROI Terror, Brecha IA & Tech, Retención IA)*
  4. *Qué Aprender de Este Proyecto (Data Science + BI)*

---

### 👤 Página 11 — Autor Oficial (`p11_autor`)
* Ficha completa oficial de **Ing. Juancito Peña Vizcaíno** (`HTML_Pagina_Autor_JPV`) + **5 logos HD sociales clicables** (`LinkedIn`, `YouTube`, `GitHub`, `Instagram`, `Facebook`).

---

## 🔍 5. Catálogo de los 10 Tooltips Panorámicos HTML/SVG

<div align="center">
  <img src="docs/images/03_tooltip_cluster_hd.png" alt="Tooltip Panorámico HTML/SVG con Portadas HD" width="90%" style="border-radius: 10px;" />
</div>

Todos los tooltips usan **`page/2.0.0/schema.json`**, vínculo **`visualContainerObjects.visualTooltip` (`type: 'Canvas'`)**, `overflow: hidden` (cero scroll) y desempate determinista por llave primaria única `Fact_TMDB_Enriquecido[show_id], ASC` (cero empates ni recortes):

| # | Página Tooltip | Dimensión | Visuales Vinculados | Contenido |
| :---: | :--- | :---: | :--- | :--- |
| 1 | `TT_01_Evolucion` | `780×500` | `p1` Evolución Anual | KPIs del año + Barra Mix + Top 3 Portadas HD |
| 2 | `TT_02_Genero` | `780×500` | `p1` Top Géneros | KPIs del género + Barra Mix + Top 3 Portadas HD |
| 3 | `TT_03_Audiencia` | `780×500` | `p1` Donut Audiencia | KPIs del segmento + Barra Mix + Top 3 Portadas HD |
| 4 | `TT_04_Pais` | `780×500` | `p1` Top Países | KPIs del país + Taquilla + Top 3 Portadas HD |
| 5 | `TT_05_Cluster` | `780×500` | `p2` Mapa Clusters 2D | KPIs del Cluster NLP + Barra Mix + Top 3 Portadas HD |
| 6 | `TT_06_Tono` | `780×500` | `p2` Tono Sinopsis | KPIs del tono + Barra Mix + Top 3 Portadas HD |
| 7 | `TT_07_Productora` | `780×500` | `p4` Top Productoras | KPIs financieros de la productora + Top 3 Portadas HD |
| 8 | `TT_08_BoxOffice` | `860×520` | `p4` Dispersión Box Office | **Portada Gigante (`225×335`)** + Finanzas + **4 Fotos Elenco** |
| 9 | `TT_09_Ficha` | `860×520` | **Todas las 6 tablas** (`p3`, `p5`–`p9`) | **Portada Gigante (`225×335`)** + Sinopsis + KPIs + **4 Fotos Elenco** |
| 10 | `TT_10_Estrenos` | `780×500` | Líneas de `Navidad`, `Terror`, `IA`, `Animadas` | KPIs del año temático + Top 3 Portadas HD |

---

## ⚙️ 6. Tutorial Paso a Paso: Cómo Reproducir el Proyecto

### Paso 1: Configurar credenciales seguras (Zero Trust)
Crea el archivo `.env` en la raíz del proyecto (ya excluido en `.gitignore`):
```env
TMDB_API_KEY=tu_api_key_de_tmdb
TMDB_API_BASE_URL=https://api.themoviedb.org/3
TMDB_IMG_BASE_URL=https://image.tmdb.org/t/p/w500
```

### Paso 2: Ejecutar Pipeline de Ciencia de Datos & Modelo Estrella
```powershell
python scripts/pipeline_ds.py
```
Genera `Fact_Titulos.csv`, `Dim_Calendario.csv`, `Dim_Clusters.csv`, las 4 tablas puente (`Bridge_*`) y `Fact_Recomendaciones.csv` (`44,035` recomendaciones Top-5).

### Paso 3: Enriquecimiento Completo con TMDb API (Caché Incremental + Rate Limiter)
```powershell
python scripts/enrich_tmdb_full.py
```
* Ritmo seguro `16 req/s` (6 hilos), manejo automático de `HTTP 429` y checkpoints cada 250 títulos en `data/tmdb_cache.json`.
* Exporta `Fact_TMDB_Enriquecido.csv`, `Dim_Talento_TMDB.csv` y el Excel Maestro `data/Streaming_Master_DB.xlsx`.

### Paso 4: Abrir en Power BI Desktop y Validar Zero-Frown
1. Abre `pbip/Streaming_Analytics_DS_PBI.pbip` en **Power BI Desktop (2.160+)**.
2. Haz clic en **Actualizar (Refresh)** para sincronizar las 12 tablas.
3. Valida la integridad del proyecto antes de cualquier commit:
```powershell
python "C:\Users\User\.gemini\skills\tmdl-pbip-strict-validator-jpv\scripts\validar_tmdl_pbip_global.py" "pbip"
```

---

## 👨‍💻 7. Autor

**Ing. Juancito Peña Vizcaíno**
*Ingeniero en Sistemas y Computación · Postgrado en Ingeniería de Software · Maestría en Sistemas Mención Gerencial (Universidad Dominicana O&M)*
*Data Analyst · Full Stack Dev · AI & API Expert · Líder I+D+i · Docente Universitario*

* 🔗 **LinkedIn:** [linkedin.com/in/juancitopeña](https://www.linkedin.com/in/juancitope%C3%B1a/)
* ▶️ **YouTube:** [@JuancitoDevV](https://www.youtube.com/@JuancitoDevV)
* 💻 **GitHub:** [github.com/JUANCITOPENA](https://github.com/JUANCITOPENA)
* 🐦 **X / Twitter:** [@JuancitoPenaV](https://twitter.com/JuancitoPenaV)
* 📸 **Instagram:** [@juancito.pena.v](https://www.instagram.com/juancito.pena.v/)
* ✉️ **Email:** `juancito.pena@gmail.com`

---
<div align="center">
  <sub>© 2026 Ing. Juancito Peña Vizcaíno · Streaming Analytics & Data Science 360° · Zero-Frown Verified</sub>
</div>
