"""
Classification engine for Metagenomics & Bioinformatics papers.
Maps papers to one or more curated categories with custom colors, icons, and priority weights.
"""

import re
from typing import Dict, List, Tuple, Any

CATEGORIES: Dict[str, Dict[str, Any]] = {
    "environmental_soil": {
        "id": "environmental_soil",
        "name": "Ambiental & Suelos",
        "icon": "sprout",
        "badge_bg": "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
        "dot_color": "#10b981",
        "description": "Microbioma de suelos, pastizales, turberas, rizósfera y ciclos biogeoquímicos (C, N, N2O, CH4)",
        "priority_boost": 1.4,
        "keywords": [
            r"\bsoil\b", r"\bsuelos?\b", r"\brhizosphere\b", r"\bpeatlands?\b", r"\barable\b",
            r"\bgrassland\b", r"\bpastizales?\b", r"\bpasture\b", r"\bagricultur\w*",
            r"\bdenitrif\w*", r"\bnitrous oxide\b", r"\bn2o\b", r"\bmethanog\w*", r"\bmcra\b",
            r"\bchthoniobacter\w*", r"\bverrucomicrobi\w*", r"\bmycorrhiz\w*", r"\bdrought\b",
            r"\bcarbon cycle\b", r"\bnitrogen cycle\b", r"\bterrestrial microbiome\b"
        ]
    },
    "metabarcoding_amplicons": {
        "id": "metabarcoding_amplicons",
        "name": "Metabarcoding & Amplicones",
        "icon": "dna",
        "badge_bg": "bg-cyan-500/10 text-cyan-400 border-cyan-500/30",
        "dot_color": "#06b6d4",
        "description": "Secuenciación de amplicones 16S, ITS, 18S, primers, DADA2, ASVs y bases de referencia",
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
        "description": "Secuenciación de ADN total, metagenómica shotgun, short-reads, k-mers y perfiles taxonómicos",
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
        "description": "Metagenome-Assembled Genomes (MAGs), binning, CheckM y recuperación de genomas no cultivados",
        "priority_boost": 1.3,
        "keywords": [
            r"\bmags?\b", r"\bmetagenome-assembled genomes?\b", r"\bbinning\b", r"\bbinner\w*",
            r"\bmetabat\w*", r"\bmaxbin\w*", r"\bsemibin\w*", r"\bconcoct\b", r"\bvamb\b",
            r"\bcheckm\w*", r"\bgtdb\w*", r"\bdrep\b", r"\buncultivated\b", r"\bgenome recovery\b",
            r"\bco-assembly\b", r"\bcompleteness and contamination\b"
        ]
    },
    "long_reads": {
        "id": "long_reads",
        "name": "Long-Reads & Híbridos",
        "icon": "zap",
        "badge_bg": "bg-amber-500/10 text-amber-400 border-amber-500/30",
        "dot_color": "#f59e0b",
        "description": "Oxford Nanopore (ONT), PacBio HiFi, grafos de ensamblado y metagenómica híbrida",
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
        "description": "Foundation models, embeddings de secuencias, transformers biológicos y deep learning en genómica",
        "priority_boost": 1.3,
        "keywords": [
            r"\bfoundation models?\b", r"\bgenomic foundation\b", r"\bdnabert\w*", r"\besm\b",
            r"\bhyenadna\b", r"\btransformers?\b", r"\bdeep learning\b", r"\blarge language models?\b",
            r"\bllms?\b", r"\bsequence representations?\b", r"\bembeddings?\b", r"\bneural network\w*",
            r"\bmachine learning\b", r"\bcontrastive learning\b", r"\bzero-shot\b"
        ]
    },
    "virome_phages": {
        "id": "virome_phages",
        "name": "Viroma, Fagos & MGEs",
        "icon": "virus",
        "badge_bg": "bg-rose-500/10 text-rose-400 border-rose-500/30",
        "dot_color": "#f43f5e",
        "description": "Metagenómica viral, fagos, profagos, plásmidos, resistoma (AMR) y CRISPR-Cas",
        "priority_boost": 1.15,
        "keywords": [
            r"\bvirom\w*", r"\bphages?\b", r"\bbacteriophages?\b", r"\bprophages?\b",
            r"\bviral metagenom\w*", r"\bcrispr\w*", r"\bplasmids?\b", r"\bplasmidome\b",
            r"\bmobile genetic elements?\b", r"\bmges?\b", r"\bamr\b", r"\bresistome\b",
            r"\bantimicrobial resistance\b"
        ]
    },
    "pipelines_software": {
        "id": "pipelines_software",
        "name": "Pipelines & Herramientas",
        "icon": "terminal",
        "badge_bg": "bg-slate-500/10 text-slate-400 border-slate-500/30",
        "dot_color": "#94a3b8",
        "description": "Workflows en Nextflow, Snakemake, software en Rust/C++/Python, benchmarks y reproducibilidad",
        "priority_boost": 1.25,
        "keywords": [
            r"\bnextflow\b", r"\bnf-core\b", r"\bsnakemake\b", r"\bpipelines?\b", r"\bworkflow\b",
            r"\bsoftware package\b", r"\bopen-source tool\b", r"\bcli tool\b", r"\brust\b",
            r"\bbenchmark\w*", r"\bscalab\w*", r"\breproducib\w*", r"\bconda\b", r"\bsingularity\b"
        ]
    },
    "biostats_ecology": {
        "id": "biostats_ecology",
        "name": "Bioestadística & Ecología",
        "icon": "bar-chart-3",
        "badge_bg": "bg-teal-500/10 text-teal-400 border-teal-500/30",
        "dot_color": "#14b8a6",
        "description": "Abundancia diferencial (ANCOM, ALDEx), diversidad alfa/beta, redes ecológicas y composición",
        "priority_boost": 1.15,
        "keywords": [
            r"\bdifferential abundance\b", r"\bancom\w*", r"\baldex\w*", r"\bdeseq\w*",
            r"\bcompositional data\b", r"\bco-occurrence\b", r"\becological networks?\b",
            r"\bbeta diversity\b", r"\balpha diversity\b", r"\bmicrobiome ecology\b",
            r"\bmultivariate analysis\b"
        ]
    },
    "clinical_health": {
        "id": "clinical_health",
        "name": "Clínica & Salud",
        "icon": "heart-pulse",
        "badge_bg": "bg-pink-500/10 text-pink-400 border-pink-500/30",
        "dot_color": "#ec4899",
        "description": "Metagenómica diagnóstica, patógenos, microbioma intestinal humano e infecciones",
        "priority_boost": 0.9,  # User explicitly noted they focus on environmental, but wants the category
        "keywords": [
            r"\bclinical metagenom\w*", r"\bhuman gut\b", r"\bgut microbiome\b", r"\bpatient\w*",
            r"\bhospital\b", r"\bpathogen detection\b", r"\binfectious disease\b", r"\bbloodstream\b",
            r"\bcancer\b", r"\btumor\b", r"\bhost-associated\b"
        ]
    }
}


def classify_paper(title: str, abstract: str = "", metadata: Dict[str, Any] = None) -> Tuple[str, List[str], float]:
    """
    Classifies a paper based on title, abstract, and metadata keywords.
    Returns:
        primary_category (str)
        secondary_categories (List[str])
        category_boost (float)
    """
    text = f"{title} {abstract}".lower()
    scores = {}
    
    for cat_id, cat_info in CATEGORIES.items():
        score = 0
        for pattern in cat_info["keywords"]:
            matches = len(re.findall(pattern, text))
            if matches > 0:
                # Title matches have higher weight
                title_matches = len(re.findall(pattern, title.lower()))
                score += (title_matches * 3) + matches
                
        if score > 0:
            scores[cat_id] = score * cat_info["priority_boost"]
            
    if not scores:
        # Fallback category
        return "environmental_soil", [], 1.0
        
    sorted_cats = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    primary_category = sorted_cats[0][0]
    secondary_categories = [c[0] for c in sorted_cats[1:3] if c[1] > 2.0]
    boost = CATEGORIES[primary_category]["priority_boost"]
    
    return primary_category, secondary_categories, boost


def get_category_info(category_id: str) -> Dict[str, Any]:
    return CATEGORIES.get(category_id, CATEGORIES["environmental_soil"])


def get_all_categories() -> List[Dict[str, Any]]:
    return list(CATEGORIES.values())
