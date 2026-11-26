# 🧉 La Batidora: Paper Discovery & Curation System

> Plataforma inteligente, rápida y personalizable para descubrimiento, clasificación temática y archivo de literatura científica. Soporte de citas en formato **APA (7ª ed.)**, integración con **Zotero** y búsqueda en **OpenAlex**, **PubMed**, **bioRxiv** y **arXiv**.

------------------------------------------------------------------------

## 🌟 Características Principales

- 📑 **Vista en Lista Compacta:** Diseño limpio y de alta densidad de información, ideal para revisar decenas de artículos rápidamente.
- 🎯 **11 Categorías Especializadas:**
  - 🏆 **Descubrimientos Canónicos**
  - 🌾 **Suelo & Rizósfera**
  - 🌊 **Agua de Océano & Marino**
  - 🪨 **Sedimentos**
  - 💧 **Agua No Oceánica**
  - 🧬 **Metabarcoding & Amplicones**
  - 🔬 **ADN Total / Shotgun Illumina**.
  - 🧩 **Ensamblado & MAGs**
  - ⚡ **Long-Reads**
  - 🤖 **IA & Modelos de Secuencias**
  - ⚙️ **Pipelines & Herramientas**
- 💡 **Highlight Sintético**
- 📋 **Citas en APA (7ª ed.) y BibTeX:** Botón directo para copiar la referencia bibliográfica con un solo clic.
- 📥 **Integración con Zotero:**
  - Compatible con la extensión **Zotero Connector** en Chrome/Firefox
  - Botón `📋 DOI` para copiar el identificador y pegarlo en la varita mágica 🪄 de Zotero Desktop.
- 🌐 **Búsqueda Multifuente:**
  - **OpenAlex API:** El catálogo científico abierto más grande del mundo (250M+ de publicaciones de IEEE, Elsevier, Nature, Springer, etc.).
  - **NCBI PubMed:** Artículos peer-reviewed indexados con abstracts y DOIs.
  - **bioRxiv & arXiv:** Preprints recientes
- ⚡ **Modo Dual:**
  - **Local Interactivo:** Servidor ultrarrápido en Python puro (`python run.py server`) en `http://localhost:8000`.
  - **GitHub Pages:** Web estática auto-contenida en `docs/` con actualización semanal automática mediante **GitHub Actions**.

------------------------------------------------------------------------

## 🚀 Inicio Rápido

### 1. Clonar el repositorio

``` bash
git clone https://github.com/luciaortizrocca-web/metagenomics-paper-radar.git
cd metagenomics-paper-radar
```

### 2. Iniciar el Dashboard Web

``` bash
python run.py server
```

Abre tu navegador en <http://localhost:8000>.

------------------------------------------------------------------------

## 🛠️ Comandos CLI (`run.py`)

| Comando | Descripción |
|:-----------------------------------|:-----------------------------------|
| `python run.py server` | Inicia el servidor web interactivo local en el puerto 8000 (o `--port 8080`). |
| `python run.py update` | Consulta nuevas publicaciones en **OpenAlex**, **PubMed**, **bioRxiv** y **arXiv**, clasifica y actualiza el ranking. |
| `python run.py zotero` | Re-analiza la base de datos local de Zotero y recalibra el perfil de intereses. |
| `python run.py export` | Genera la versión estática auto-contenida en `docs/` para GitHub Pages. |
| `python run.py stats` | Muestra en consola el resumen de papers indexados y por categoría. |

------------------------------------------------------------------------

## 🛠️ Cómo Adaptar este Proyecto a Otra Disciplina

El sistema es 100% modular. Si querés adaptarlo a otro área científico tenés que modificar 2 archivos:

### 1. Cambiar las consultas de búsqueda

En [`src/fetchers/openalex_fetcher.py`](src/fetchers/openalex_fetcher.py): Cambiá la lista `TARGET_QUERIES` por los temas de tu área:

``` python
TARGET_QUERIES = [
   "XXX",
    "XXX"
]
```

En [`src/fetchers/arxiv_fetcher.py`](src/fetchers/arxiv_fetcher.py): Cambiá las categorías de biología (`q-bio`) por las de tu disciplina :

``` python
query = 'XXX OR XXX'
```

*(Y en `src/engine/pipeline.py`, si no investigás en biología, podés comentar las llamadas a `biorxiv` y `pubmed`).*

### 2. Cambiar las categorías visuales

En [`src/engine/classifier.py`](src/engine/classifier.py): Reemplazá las categorías por las tuyas con sus palabras clave, iconos y colores:

``` python
```

### 3. Actualizar la base de datos

``` bash
python run.py update
python run.py server
```

------------------------------------------------------------------------

## 🌐 Despliegue en GitHub & GitHub Pages

Para ver tu radar en el trabajo sin instalar nada:

1.  **Subir el código a GitHub:**

    ``` bash
    git remote add origin https://github.com/luciaortizrocca-web/metagenomics-paper-radar.git
    git branch -M main
    git push -u origin main
    ```

2.  **Activar GitHub Pages:**

    - En tu repositorio de GitHub, andá a **Settings** \> **Pages**.
    - En **Build and deployment** \> **Source**, seleccioná: **Deploy from a branch** -\> Rama **`main`**, carpeta **`/docs`**.
    - GitHub te dará tu link público o privado: 👉 `https://luciaortizrocca-web.github.io/metagenomics-paper-radar/`

3.  **Actualizaciones automáticas:**

    - El archivo `.github/workflows/update_radar.yml` ya está configurado para ejecutarse **todos los lunes a las 08:00 UTC** en GitHub Actions de forma 100% gratuita.

------------------------------------------------------------------------

## 📂 Estructura del Repositorio

```         
metagenomics-paper-radar/
├── data/
│   ├── radar.sqlite            # Base SQLite local (papers, feedback_log, profile)
│   └── zotero_profile.json     # Perfil léxico y temático extraído de Zotero
├── docs/                       # Web estática lista para GitHub Pages
│   ├── index.html              # Interfaz web auto-contenida con pre-renderizado
│   └── papers.json             # Catálogo completo en JSON
├── src/
│   ├── app/
│   │   ├── server.py           # Servidor HTTP/REST ligero en Python estándar
│   │   ├── renderer.py         # Inyector de papers y COinS pre-renderizados en HTML
│   │   └── templates/
│   │       └── index.html      # UI moderna en modo lista (Tailwind CSS, Lucide icons)
│   ├── data/
│   │   ├── database.py         # Capa de datos SQLite y feedback
│   │   └── canonical_papers.py # Colección curada de descubrimientos canónicos
│   ├── engine/
│   │   ├── zotero_ingest.py    # Lector de la base local de Zotero
│   │   ├── classifier.py       # Clasificador con taxonomía de nichos ambientales
│   │   ├── summarizer.py       # Generador del 'Por qué te interesa'
│   │   ├── citation.py         # Generador de citas APA (7ª ed.) y OpenURL COinS
│   │   ├── scorer.py           # Ponderación semántica y adaptación por feedback
│   │   └── pipeline.py         # Orquestador del flujo de búsqueda y scoring
│   ├── fetchers/
│   │   ├── openalex_fetcher.py # API de OpenAlex (Consensus & Academic search)
│   │   ├── pubmed_fetcher.py   # API de NCBI PubMed / Europe PMC
│   │   ├── biorxiv_fetcher.py  # API oficial de bioRxiv
│   │   └── arxiv_fetcher.py    # API de arXiv (q-bio, cs, eess)
│   └── exporter.py             # Generador de bundle estático para GitHub Pages
├── .github/
│   └── workflows/
│       └── update_radar.yml    # Workflow de GitHub Actions (actualización semanal)
├── requirements.txt            # Dependencias mínimas (requests)
├── run.py                      # CLI principal del sistema
└── README.md                   # Documentación técnica completa
```
