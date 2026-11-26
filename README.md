# 🧬 MetaRadar: Metagenomics & Bioinformatics Paper Discovery

> Sistema inteligente y personalizado de descubrimiento, clasificación temática y archivo de literatura científica en **metagenómica, bioinformática ambiental, metabarcoding, ADN total Illumina, tecnologías long-reads e IA genómica**. Inspirado en el concepto de Andrej Karpathy y calibrado con biblioteca de **Zotero**.

---

## 🌟 Características Principales

- 🎯 **10 Categorías Temáticas Especializadas:**
  - 🌾 **Ambiental & Suelos:** Dinámica de suelos, pastizales, turberas, ciclos C/N/N2O/CH4, arqueas metanógenas (*mcrA*).
  - 🧬 **Metabarcoding & Amplicones:** 16S rRNA, ITS, 18S, primers, DADA2, ASVs y bases de referencia (SILVA, Greengenes).
  - 🔬 **ADN Total / Shotgun Illumina:** Secuenciación de ADN total, k-mers, ensamblado short-read y perfiles funcionales/taxonómicos.
  - 🧩 **Ensamblado & MAGs:** Metagenome-Assembled Genomes, binning (MetaBAT, MaxBin, SemiBin), evaluación CheckM y desreplicación.
  - ⚡ **Long-Reads & Híbridos:** Oxford Nanopore (ONT), PacBio HiFi, metagenómica en tiempo real y grafos de ensamblado.
  - 🤖 **IA & Modelos de Secuencias:** Foundation models (ESM, DNABERT), transformers biológicos y embeddings de secuencias.
  - 🦠 **Viroma, Fagos & MGEs:** Identificación de fagos/profagos, CRISPR-Cas spacers, plásmidos y resistoma (AMR).
  - ⚙️ **Pipelines & Herramientas:** Workflows en Nextflow (`nf-core`), Snakemake, herramientas CLI en Rust/Python/C++ y benchmarks.
  - 📊 **Bioestadística & Ecología:** Abundancia diferencial (ANCOM-BC, ALDEx2), diversidad alfa/beta y redes ecológicas.
  - 🏥 **Clínica & Salud:** Diagnóstico metagenómico, patógenos y microbioma intestinal.

- 💡 **Highlight Sintético ("Por qué te interesa"):** En lugar de abstracts interminables, extrae el aporte clave (ej. nuevo método, benchmark, pipeline o hallazgo biogeoquímico).
- 🐦 **Generador de Borradores de Tweet:** Modal de un clic con título, highlight, enlace directo y hashtags listos para copiar o publicar en X.
- 🔄 **Bucle de Aprendizaje Continuo (Feedback Loop):**
  - **Tuiteado** / **Leído** / **Favorito**: Refuerza positivamente el peso de los temas asociados en el ranking.
  - **No me interesa / Descartar**: Aplica un factor atenuador para reducir artículos similares en el futuro.
- ⚡ **Modo Dual:**
  - **Local Interactivo:** Servidor rápido (`python run.py server`) en `http://localhost:8000` con cero dependencias externas pesadas.
  - **GitHub Pages & Actions:** Despliegue estático automatizado en la carpeta `docs/` con actualización programada semanal vía GitHub Actions.

---

## 🚀 Inicio Rápido

### 1. Clonar o ingresar al directorio
```bash
cd metagenomics-paper-radar
```

### 2. Iniciar el Dashboard Web Local
```bash
python run.py server
```
Abre tu navegador en [http://localhost:8000](http://localhost:8000).

---

## 🛠️ Comandos Disponibles

El CLI `run.py` incluye todas las herramientas de gestión:

| Comando | Descripción |
| :--- | :--- |
| `python run.py server` | Inicia el servidor web interactivo local en el puerto 8000 (o `--port 8080`). |
| `python run.py update` | Consulta nuevas publicaciones en **bioRxiv**, **Europe PMC / PubMed** y **arXiv**, clasifica y actualiza el ranking. |
| `python run.py zotero` | Re-analiza la base de datos local de Zotero y recalibra el perfil de intereses. |
| `python run.py export` | Genera la versión estática auto-contenida en `docs/` para GitHub Pages. |
| `python run.py stats` | Muestra en consola el resumen de papers indexados, leídos, tuiteados y por categoría. |

---

## 🌐 Despliegue en GitHub & GitHub Pages

Para publicar tu radar en tu cuenta de GitHub (`luciaortizrocca-web`):

1. **Crear el repositorio en GitHub:** (ej. `metagenomics-paper-radar`).
2. **Vincular el origen y subir los cambios:**
   ```bash
   git remote add origin https://github.com/luciaortizrocca-web/metagenomics-paper-radar.git
   git branch -M main
   git push -u origin main
   ```
3. **Activar GitHub Pages:**
   - En tu repositorio de GitHub, ve a **Settings** > **Pages**.
   - En **Build and deployment** > **Source**, selecciona **GitHub Actions** (o la rama `main` carpeta `/docs`).
4. **Actualizaciones automáticas:**
   - El archivo `.github/workflows/update_radar.yml` ya está configurado para ejecutarse **todos los lunes a las 08:00 UTC** o de forma manual con el botón **Run workflow** desde la pestaña *Actions*.

---

## 📂 Estructura del Proyecto

```
metagenomics-paper-radar/
├── data/
│   ├── radar.sqlite            # Base SQLite local (papers, feedback_log, profile)
│   └── zotero_profile.json     # Perfil léxico y temático extraído de Zotero
├── docs/                       # Build estático listo para GitHub Pages
│   ├── index.html              # Interfaz web auto-contenida
│   └── papers.json             # Catálogo de artículos y metadatos
├── src/
│   ├── app/
│   │   ├── server.py           # Servidor HTTP/REST ligero (Python standard library)
│   │   └── templates/
│   │       └── index.html      # UI moderna (Tailwind CSS, Lucide icons, Dark mode)
│   ├── data/
│   │   └── database.py         # Capa de datos, queries y registro de feedback
│   ├── engine/
│   │   ├── zotero_ingest.py    # Lector y extractor léxico de Zotero SQLite
│   │   ├── classifier.py       # Clasificador con taxonomía de 10 categorías
│   │   ├── summarizer.py       # Generador del 'Por qué te interesa' y tweet draft
│   │   ├── scorer.py           # Ponderación semántica y adaptación por feedback
│   │   └── pipeline.py         # Orquestador del flujo de ingesta y scoring
│   ├── fetchers/
│   │   ├── biorxiv_fetcher.py  # API oficial de bioRxiv
│   │   ├── pubmed_fetcher.py   # API REST de Europe PMC / PubMed
│   │   └── arxiv_fetcher.py    # API de arXiv (q-bio.GN / cs.CE)
│   └── exporter.py             # Generador de bundle estático para GitHub Pages
├── .github/
│   └── workflows/
│       └── update_radar.yml    # Workflow de GitHub Actions (actualización semanal)
├── requirements.txt            # Dependencias mínimas (requests)
├── run.py                      # CLI principal del sistema
└── README.md                   # Documentación técnica
```
