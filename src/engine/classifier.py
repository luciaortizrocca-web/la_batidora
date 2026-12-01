"""
Classification engine for Metagenomics & Environmental Bioinformatics papers.
Specialized environmental niches: Suelo, Océano, Sedimentos, Agua Dulce/No oceánica,
plus core bioinformatics technologies: Metabarcoding, Shotgun, MAGs, Long-reads, IA, Pipelines.
"""

import re
from typing import Dict, List, Tuple, Any

CATEGORIES: Dict[str, Dict[str, Any]] = {
    "canonicos": {
        "id": "canonicos",
        "name": "Descubrimientos Canónicos",
        "icon": "award",
        "badge_bg": "bg-amber-500/10 text-amber-300 border-amber-500/40",
        "dot_color": "#f59e0b",
        "description": "Lecturas fundamentales e históricas que todo bioinformático debe conocer",
        "priority_boost": 1.5,
        "keywords": [
            r"\blandmark\b", r"\bclassic\b", r"\bfoundational\b"
        ]
    },
    "suelo": {
        "id": "suelo",
        "name": "Suelo & Rizósfera",
        "icon": "sprout",
        "badge_bg": "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
        "dot_color": "#10b981",
        "description": "Microbioma del suelo, pastizales, turberas, rizósfera, sequía y ciclos C/N/N2O/CH4",
        "priority_boost": 1.45,
        "keywords": [
            r"\bsoil\b", r"\bsoils\b", r"\bsuelos?\b", r"\brhizosphere\b", r"\brizosfera\b",
            r"\bpeatland\w*", r"\bturbera\w*", r"\barable\b", r"\bgrassland\b", r"\bpastizales?\b",
            r"\bpasture\b", r"\bagricultur\w*", r"\bdenitrif\w*", r"\bnitrous oxide\b", r"\bn2o\b",
            r"\bmethanog\w*", r"\bmcra\b", r"\bchthoniobacter\w*", r"\bverrucomicrobi\w*",
            r"\bmycorrhiz\w*", r"\bdrought\b", r"\bcarbon cycle\b", r"\bnitrogen cycle\b"
        ]
    },
    "oceano_marino": {
        "id": "oceano_marino",
        "name": "Agua de Océano & Marino",
        "icon": "waves",
        "badge_bg": "bg-blue-500/10 text-blue-400 border-blue-500/30",
        "dot_color": "#3b82f6",
        "description": "Metagenómica marina, microbioma pelágico, arrecifes, agua de mar y océanos",
        "priority_boost": 1.35,
        "keywords": [
            r"\bocean\w*", r"\bmarine\b", r"\bmarino\b", r"\bmarina\b", r"\bseawater\b",
            r"\bpelagic\b", r"\bcoral reef\w*", r"\btara oceans?\b", r"\bopen ocean\b",
            r"\bphytoplankton\b", r"\bmarine microbiome\b", r"\bdeep sea\b", r"\bsalinity\b",
            r"\bmarine bacteria\b", r"\bcoastal water\w*", r"\boceanic\b"
        ]
    },
    "sedimentos": {
        "id": "sedimentos",
        "name": "Sedimentos",
        "icon": "mountain",
        "badge_bg": "bg-amber-500/10 text-amber-400 border-amber-500/30",
        "dot_color": "#f59e0b",
        "description": "Sedimentos marinos, estuarinos, fluviales, lacustres, bentos y zonas anóxicas",
        "priority_boost": 1.35,
        "keywords": [
            r"\bsediment\w*", r"\bsedimento\w*", r"\bbenthic\b", r"\bbentos\b", r"\bestuar\w*",
            r"\banoxic sediment\w*", r"\bintertidal sediment\w*", r"\bcoastal sediment\w*",
            r"\bmarine sediment\w*", r"\blake sediment\w*", r"\bsedimentary\b", r"\bmud\b"
        ]
    },
    "agua_dulce": {
        "id": "agua_dulce",
        "name": "Agua No Oceánica (Dulce)",
        "icon": "droplet",
        "badge_bg": "bg-sky-500/10 text-sky-400 border-sky-500/30",
        "dot_color": "#0ea5e9",
        "description": "Ríos, lagos, lagunas, acuíferos, aguas subterráneas, glaciares y humedales continentales",
        "priority_boost": 1.35,
        "keywords": [
            r"\bfreshwater\b", r"\bagua dulce\b", r"\briver\w*", r"\bríos?\b", r"\blake\w*",
            r"\blagos?\b", r"\blagoon\w*", r"\blagunas?\b", r"\bgroundwater\b", r"\bacuífer\w*",
            r"\baquifer\w*", r"\bwetland\w*", r"\bhumedal\w*", r"\bglacier\w*", r"\bglaciar\w*",
            r"\bstream\w*", r"\barroyo\w*", r"\bwastewater\b", r"\bpond\w*"
        ]
    },
    "metabarcoding_amplicons": {
        "id": "metabarcoding_amplicons",
        "name": "Metabarcoding & Amplicones",
        "icon": "dna",
        "badge_bg": "bg-cyan-500/10 text-cyan-400 border-cyan-500/30",
        "dot_color": "#06b6d4",
        "description": "16S rRNA, ITS, 18S, primers, DADA2, ASVs, QIIME 2 y bases de referencia (SILVA, UNITE)",
        "priority_boost": 1.35,
        "keywords": [
            r"\b16s\b", r"\b16s rrna\b", r"\bits\b", r"\bits1\b", r"\bits2\b", r"\b18s\b",
            r"\bamplicon\w*", r"\bmetabarcoding\b", r"\bdada2\b", r"\basvs?\b", r"\botus?\b",
            r"\bprimer\w*", r"\bsilva\b", r"\bgreengenes\b", r"\bqiime\b", r"\bqiime2\b",
            r"\bmothur\b", r"\bunite\b", r"\bv4 region\b", r"\bv3-v4\b"
        ]
    },
    "shotgun_illumina": {
        "id": "shotgun_illumina",
        "name": "ADN Total / Shotgun Illumina",
        "icon": "microscope",
        "badge_bg": "bg-indigo-500/10 text-indigo-400 border-indigo-500/30",
        "dot_color": "#6366f1",
        "description": "Secuenciación de ADN total, short-reads, k-mers, perfiles taxonómicos/funcionales (Kraken, MetaPhlAn)",
        "priority_boost": 1.35,
        "keywords": [
            r"\bshotgun metagenom\w*", r"\bwhole metagenome\b", r"\badn total\b", r"\btotal dna\b",
            r"\billumina\b", r"\bshort-reads?\b", r"\bk-mers?\b", r"\bkmer\b", r"\bkraken\w*",
            r"\bbracken\b", r"\bmetaphlan\w*", r"\bhumann\w*", r"\bfunctional profiling\b",
            r"\btaxonomic profiling\b", r"\bshort-read assembly\b", r"\bmegahit\b", r"\bspades\b"
        ]
    },
    "mags_binning": {
        "id": "mags_binning",
        "name": "Ensamblado & MAGs",
        "icon": "layers",
        "badge_bg": "bg-purple-500/10 text-purple-400 border-purple-500/30",
        "dot_color": "#a855f7",
        "description": "Metagenome-Assembled Genomes (MAGs), algoritmos de binning (MetaBAT, SemiBin), CheckM",
        "priority_boost": 1.3,
        "keywords": [
            r"\bmags?\b", r"\bmetagenome-assembled genomes?\b", r"\bbinning\b", r"\bbinner\w*",
            r"\bmetabat\w*", r"\bmaxbin\w*", r"\bsemibin\w*", r"\bconcoct\b", r"\bvamb\b",
            r"\bcheckm\w*", r"\bgtdb\w*", r"\bdrep\b", r"\buncultivated\b", r"\bgenome recovery\b",
            r"\bco-assembly\b"
        ]
    },
    "long_reads": {
        "id": "long_reads",
        "name": "Long-Reads & Híbridos",
        "icon": "zap",
        "badge_bg": "bg-yellow-500/10 text-yellow-400 border-yellow-500/30",
        "dot_color": "#eab308",
        "description": "Oxford Nanopore (ONT), PacBio HiFi, metagenómica en tiempo real y grafos de ensamblado",
        "priority_boost": 1.3,
        "keywords": [
            r"\bnanopore\b", r"\bont\b", r"\bpacbio\b", r"\bhifi\b", r"\blong-reads?\b",
            r"\blong read\b", r"\bhybrid assembly\b", r"\bpolishing\b", r"\bassembly graphs?\b",
            r"\bminion\b", r"\bpromethion\b", r"\breal-time sequencing\b", r"\bflye\b", r"\bmetaflye\b"
        ]
    },
    "ai_sequence_models": {
        "id": "ai_sequence_models",
        "name": "IA & Modelos de Secuencias",
        "icon": "cpu",
        "badge_bg": "bg-fuchsia-500/10 text-fuchsia-400 border-fuchsia-500/30",
        "dot_color": "#d946ef",
        "description": "Foundation models genómicos, transformers biológicos, embeddings y deep learning",
        "priority_boost": 1.3,
        "keywords": [
            r"\bfoundation models?\b", r"\bgenomic foundation\b", r"\bdnabert\w*", r"\besm\b",
            r"\bhyenadna\b", r"\btransformers?\b", r"\bdeep learning\b", r"\blarge language models?\b",
            r"\bllms?\b", r"\bsequence representations?\b", r"\bembeddings?\b", r"\bneural network\w*",
            r"\bmachine learning\b"
        ]
    },
    "pipelines_software": {
        "id": "pipelines_software",
        "name": "Pipelines & Herramientas",
        "icon": "terminal",
        "badge_bg": "bg-slate-500/10 text-slate-400 border-slate-500/30",
        "dot_color": "#94a3b8",
        "description": "Nextflow (nf-core), Snakemake, software en Rust/C++/Python, benchmarks y reproducibilidad",
        "priority_boost": 1.25,
        "keywords": [
            r"\bnextflow\b", r"\bnf-core\b", r"\bsnakemake\b", r"\bpipelines?\b", r"\bworkflow\b",
            r"\bsoftware package\b", r"\bopen-source tool\b", r"\bcli tool\b", r"\brust\b",
            r"\bbenchmark\w*", r"\bscalab\w*", r"\breproducib\w*"
        ]
    },

    # ------------------------------------------------------------------
    # Categorías del modo "búsqueda temática" (python run.py tematico).
    # Tienen keywords vacías a propósito: el radar nunca las asigna,
    # solo las asigna src/fetchers/thematic_fetcher.py.
    # ------------------------------------------------------------------
    "tm_cana": {
        "id": "tm_cana", "name": "Temático: Caña de azúcar", "icon": "wheat",
        "badge_bg": "bg-lime-500/10 text-lime-400 border-lime-500/30", "dot_color": "#84cc16",
        "description": "Microbioma del suelo y rizósfera en caña; rastrojo, quema y cosecha",
        "priority_boost": 1.0, "thematic": True, "keywords": []
    },
    "tm_suelo": {
        "id": "tm_suelo", "name": "Temático: Microbioma del suelo", "icon": "sprout",
        "badge_bg": "bg-emerald-500/10 text-emerald-300 border-emerald-500/30", "dot_color": "#34d399",
        "description": "Bacterias y hongos del suelo con 16S/ITS",
        "priority_boost": 1.0, "thematic": True, "keywords": []
    },
    "tm_manejo": {
        "id": "tm_manejo", "name": "Temático: Manejo del suelo", "icon": "tractor",
        "badge_bg": "bg-orange-500/10 text-orange-400 border-orange-500/30", "dot_color": "#f97316",
        "description": "Labranza, residuos y prácticas agrícolas vs. microbioma",
        "priority_boost": 1.0, "thematic": True, "keywords": []
    },
    "tm_temporal": {
        "id": "tm_temporal", "name": "Temático: Dinámica temporal", "icon": "calendar",
        "badge_bg": "bg-teal-500/10 text-teal-400 border-teal-500/30", "dot_color": "#14b8a6",
        "description": "Estacionalidad y variación temporal del microbioma del suelo",
        "priority_boost": 1.0, "thematic": True, "keywords": []
    },
    "tm_acoplamiento": {
        "id": "tm_acoplamiento", "name": "Temático: Bacterias-hongos", "icon": "git-merge",
        "badge_bg": "bg-rose-500/10 text-rose-400 border-rose-500/30", "dot_color": "#f43f5e",
        "description": "Acoplamiento e interacciones inter-dominio (Procrustes, Mantel, redes)",
        "priority_boost": 1.0, "thematic": True, "keywords": []
    },
    "tm_metodos": {
        "id": "tm_metodos", "name": "Temático: Métodos", "icon": "flask-conical",
        "badge_bg": "bg-violet-500/10 text-violet-400 border-violet-500/30", "dot_color": "#8b5cf6",
        "description": "SPIEC-EASI, FUNGuild, ANCOM-BC/LinDA/ALDEx2, turnover vs. nestedness (cualquier ambiente)",
        "priority_boost": 1.0, "thematic": True, "keywords": []
    },
    "tm_subtropical": {
        "id": "tm_subtropical", "name": "Temático: Subtropicales y arroz", "icon": "sun",
        "badge_bg": "bg-yellow-500/10 text-yellow-300 border-yellow-500/30", "dot_color": "#facc15",
        "description": "Suelos subtropicales y arrozales con pipelines de amplicones",
        "priority_boost": 1.0, "thematic": True, "keywords": []
    }
}


OFF_TOPIC_PATTERNS = re.compile(
    r"\b(patients?|clinical trial|colorectal|carcinoma|tumor|cancer|airways?|asthma|"
    r"human gut|gut microbiota|fecal|faecal|mouse|mice|murine|rats?|rodent|zebrafish|"
    r"culex|mosquito|west nile|dengue|malaria|sars-cov-2|covid-19|"
    r"decoction|rhinitis|biliary|omeprazole|pork|sausage|fish sauce|garlic bulbs?|cold storage)\b",
    re.IGNORECASE,
)

ENV_OR_BIOINFO_GUARD = re.compile(
    r"\b(soil|soils|rhizosphere|sugarcane|paddy|sediment|ocean|marine|seawater|freshwater|"
    r"river|lake|wetland|aquifer|metabarcoding|dada2|qiime|mags?|binning|nextflow|snakemake|"
    r"spiec-easi|funguild|ancom-bc|aldex2|metagenome-assembled)\b",
    re.IGNORECASE,
)


def classify_paper(title: str, abstract: str = "", metadata: Dict[str, Any] = None) -> Tuple[Any, List[str], float]:
    text = f"{title} {abstract}".lower()

    # Reject obvious clinical / veterinary / food-only noise unless it explicitly mentions environmental/bioinfo terms
    if OFF_TOPIC_PATTERNS.search(text) and not ENV_OR_BIOINFO_GUARD.search(text):
        return None, [], 0.0

    scores = {}
    
    for cat_id, cat_info in CATEGORIES.items():
        if cat_info.get("thematic"):
            continue
        score = 0
        for pattern in cat_info["keywords"]:
            matches = len(re.findall(pattern, text))
            if matches > 0:
                title_matches = len(re.findall(pattern, title.lower()))
                score += (title_matches * 3) + matches
                
        if score > 0:
            scores[cat_id] = score * cat_info["priority_boost"]
            
    if not scores:
        return None, [], 0.0
        
    sorted_cats = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    primary_category, best_score = sorted_cats[0]
    if best_score < 2.0:
        return None, [], 0.0

    secondary_categories = [c[0] for c in sorted_cats[1:3] if c[1] > 2.5]
    boost = CATEGORIES[primary_category]["priority_boost"]
    
    return primary_category, secondary_categories, boost


def get_category_info(category_id: str) -> Dict[str, Any]:
    return CATEGORIES.get(category_id, CATEGORIES["suelo"])


def get_all_categories() -> List[Dict[str, Any]]:
    return list(CATEGORIES.values())
