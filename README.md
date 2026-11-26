# 🧬 MetaRadar: Paper Discovery & Curation System

> Plataforma inteligente, rápida y personalizable para descubrimiento, clasificación temática y archivo de literatura científica. Inspirada en el concepto de Andrej Karpathy, con soporte de citas en formato **APA (7ª ed.)**, integración con **Zotero** y búsqueda en **OpenAlex** (la misma base que utiliza Consensus), **PubMed**, **bioRxiv** y **arXiv**.

---

## 🌟 Características Principales

- 📑 **Vista en Lista Compacta:** Diseño limpio y de alta densidad de información, ideal para revisar decenas de artículos rápidamente.
- 🎯 **11 Categorías Especializadas (Personalizables):**
  - 🏆 **Descubrimientos Canónicos:** Lecturas históricas y fundamentales que todo bioinformático debe conocer (DADA2, Kraken, CheckM, MEGAHIT, MetaBAT 2, Nextflow, etc.).
  - 🌾 **Suelo & Rizósfera:** Dinámica edáfica, pastizales, turberas, ciclos C/N, N2O, *mcrA*, sequía y manejo.
  - 🌊 **Agua de Océano & Marino:** Microbioma pelágico, arrecifes, metagenómica de aguas abiertas.
  - 🪨 **Sedimentos:** Bentos, sedimentos marinos, estuarinos, fluviales y anóxicos.
  - 💧 **Agua No Oceánica (Dulce):** Ríos, lagos, lagunas, acuíferos subterráneos, humedales.
  - 🧬 **Metabarcoding & Amplicones:** 16S rRNA, ITS, 18S, primers, DADA2, ASVs, QIIME 2.
  - 🔬 **ADN Total / Shotgun Illumina:** Metagenómica short-read, k-mers, perfiles taxonómicos y funcionales.
  - 🧩 **Ensamblado & MAGs:** Binning (MetaBAT, SemiBin), evaluación CheckM y desreplicación.
  - ⚡ **Long-Reads & Híbridos:** Oxford Nanopore (ONT), PacBio HiFi y grafos de ensamblado.
  - 🤖 **IA & Modelos de Secuencias:** Foundation models (ESM, DNABERT), transformers biológicos y embeddings.
  - ⚙️ **Pipelines & Herramientas:** Nextflow (`nf-core`), Snakemake, software bioinformático en Rust/C++/Python y benchmarks.
- 💡 **Highlight Sintético ("Por qué te interesa"):** En lugar de abstracts interminables, extrae en una línea el aporte clave del paper.
- 📋 **Citas en APA (7ª ed.) y BibTeX:** Botón directo para copiar la referencia bibliográfica con un solo clic.
- 📥 **Integración con Zotero:** 
  - Compatible con la extensión **Zotero Connector** en Chrome/Firefox gracias a etiquetas semánticas universales **COinS** pre-renderizadas.
  - Botón `📋 DOI` para copiar el identificador y pegarlo en la varita mágica 🪄 de Zotero Desktop.
  - Botón `Guardado` para archivar el paper y sacarlo de la bandeja de novedades (Inbox).
- 🌐 **Búsqueda Multifuente (Estilo Consensus):**
  - **OpenAlex API:** El catálogo científico abierto más grande del mundo (250M+ de publicaciones de IEEE, Elsevier, Nature, Springer, etc.).
  - **NCBI PubMed:** Artículos peer-reviewed indexados con abstracts y DOIs.
  - **bioRxiv & arXiv:** Preprints recientes antes de ser revisados por pares.
- ⚡ **Modo Dual:**
  - **Local Interactivo:** Servidor ultrarrápido en Python puro (`python run.py server`) en `http://localhost:8000`.
  - **GitHub Pages:** Web estática auto-contenida en `docs/` con actualización semanal automática mediante **GitHub Actions**.

---

## 🚀 Inicio Rápido

### 1. Clonar el repositorio
```bash
git clone https://github.com/luciaortizrocca-web/metagenomics-paper-radar.git
cd metagenomics-paper-radar
```

### 2. Iniciar el Dashboard Web
```bash
python run.py server
```
Abre tu navegador en [http://localhost:8000](http://localhost:8000).

---

## 🛠️ Comandos CLI (`run.py`)

| Comando | Descripción |
| :--- | :--- |
| `python run.py server` | Inicia el servidor web interactivo local en el puerto 8000 (o `--port 8080`). |
| `python run.py update` | Consulta nuevas publicaciones en **OpenAlex**, **PubMed**, **bioRxiv** y **arXiv**, clasifica y actualiza el ranking. |
| `python run.py zotero` | Re-analiza la base de datos local de Zotero y recalibra el perfil de intereses. |
| `python run.py export` | Genera la versión estática auto-contenida en `docs/` para GitHub Pages. |
| `python run.py stats` | Muestra en consola el resumen de papers indexados y por categoría. |

---

## 🛠️ Cómo Adaptar este Proyecto a Otra Disciplina (Electrónica, Física, etc.)

El sistema es 100% modular. Si querés adaptarlo a otra área científica (por ejemplo, **Ingeniería Electrónica**), solo tenés que modificar 2 archivos:

### 1. Cambiar las consultas de búsqueda
En [`src/fetchers/openalex_fetcher.py`](src/fetchers/openalex_fetcher.py):
Cambiá la lista `TARGET_QUERIES` por los temas de tu área:
```python
TARGET_QUERIES = [
    "microcontrollers embedded systems firmware",
    "FPGA VHDL Verilog digital signal processing",
    "analog circuit design RF CMOS",
    "power electronics inverter GaN MOSFET",
    "PCB design electromagnetic compatibility EMC",
    "IoT sensors wireless communication LoRa"
]
```

En [`src/fetchers/arxiv_fetcher.py`](src/fetchers/arxiv_fetcher.py):
Cambiá las categorías de biología (`q-bio`) por las de tu disciplina (en electrónica: `eess.SP` procesamiento de señales, `eess.SY` sistemas y control, `cs.AR` arquitectura de hardware):
```python
query = 'cat:eess.SP OR cat:eess.SY OR cat:cs.AR'
```
*(Y en `src/engine/pipeline.py`, si no investigás en biología, podés comentar las llamadas a `biorxiv` y `pubmed`).*

### 2. Cambiar las categorías visuales
En [`src/engine/classifier.py`](src/engine/classifier.py):
Reemplazá las categorías por las tuyas con sus palabras clave, iconos y colores:
```python
CATEGORIES = {
    "embedded": {
        "id": "embedded",
        "name": "Sistemas Embebidos & IoT",
        "icon": "cpu",
        "badge_bg": "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
        "dot_color": "#10b981",
        "keywords": [r"\bembedded\b", r"\bmicrocontroller\b", r"\besp32\b", r"\barm\b", r"\bfirmware\b"]
    },
    "analog_rf": {
        "id": "analog_rf",
        "name": "Circuitos Analógicos & RF",
        "icon": "radio",
        "badge_bg": "bg-blue-500/10 text-blue-400 border-blue-500/30",
        "dot_color": "#3b82f6",
        "keywords": [r"\banalog\b", r"\brf\b", r"\bamplifier\b", r"\bcmos\b", r"\bmixer\b"]
    },
    "fpga": {
        "id": "fpga",
        "name": "FPGA & Hardware Digital",
        "icon": "layers",
        "badge_bg": "bg-purple-500/10 text-purple-400 border-purple-500/30",
        "dot_color": "#a855f7",
        "keywords": [r"\bfpga\b", r"\bvhdl\b", r"\bverilog\b", r"\brisc-v\b", r"\bvlsi\b"]
    }
}
```

### 3. Actualizar la base de datos
Ejecutás:
```bash
python run.py update
python run.py server
```
¡Y listo! Tenés tu Radar especializado con tus propias categorías y fuentes.

---

## 🌐 Despliegue en GitHub & GitHub Pages

Para ver tu radar en el trabajo sin instalar nada:

1. **Subir el código a GitHub:**
   ```bash
   git remote add origin https://github.com/luciaortizrocca-web/metagenomics-paper-radar.git
   git branch -M main
   git push -u origin main
   ```
2. **Activar GitHub Pages:**
   - En tu repositorio de GitHub, andá a **Settings** > **Pages**.
   - En **Build and deployment** > **Source**, seleccioná: **Deploy from a branch** -> Rama **`main`**, carpeta **`/docs`**.
   - GitHub te dará tu link público o privado:
     👉 `https://luciaortizrocca-web.github.io/metagenomics-paper-radar/`
3. **Actualizaciones automáticas:**
   - El archivo `.github/workflows/update_radar.yml` ya está configurado para ejecutarse **todos los lunes a las 08:00 UTC** en GitHub Actions de forma 100% gratuita.

---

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
