"""
Summarizer & Tweet Draft Generator.
Produces a punchy 1-line reason ("Por qué te interesa") in Spanish,
plus a publication-ready tweet draft.
"""

import re
from typing import Dict, Any, Tuple


def generate_why_relevant(title: str, abstract: str, category: str, primary_match_terms: list = None) -> str:
    """
    Constructs a sharp 1-line summary in Spanish explaining why this paper
    is relevant to someone working on metagenomics & bioinformatics.
    """
    text = f"{title}. {abstract}".lower()
    
    # 1. Action verbs and novel contributions in abstract
    is_tool = bool(re.search(r"\b(we present|we developed|we introduce|we propose|a new tool|a novel pipeline|software package|algorithm|open-source)\b", text))
    is_benchmark = bool(re.search(r"\b(benchmark|comparison|evaluated|benchmarking|systematic evaluation|performance of)\b", text))
    is_database = bool(re.search(r"\b(database|curated reference|resource|compendium|repository)\b", text))
    is_review = bool(re.search(r"\b(review|overview|perspectives|future directions|advances and challenges)\b", text))
    
    # Category-specific rationale templates
    if category == "environmental_soil":
        if re.search(r"\b(denitrif|n2o|nitrous oxide|nitrogen)\b", text):
            return "Aporta evidencia clave sobre comunidades desnitrificantes y emisión de N2O en suelos."
        elif re.search(r"\b(methanog|mcra|methane)\b", text):
            return "Enfocado en perfilado y bases de referencia para arqueas metanógenas (mcrA)."
        elif re.search(r"\b(rhizosphere|root)\b", text):
            return "Estudia la estructura y funcionalidad del microbioma en la rizósfera bajo manejo o estrés."
        elif re.search(r"\b(verrucomicrobi|chthoniobacter)\b", text):
            return "Relevante para el estudio de Verrucomicrobia y degradación de polímeros en suelos."
        elif is_tool:
            return "Nueva herramienta o metodología orientada al análisis de comunidades microbianas edáficas."
        return "Investigación sobre dinámica comunitaria y biogeoquímica en suelos o ecosistemas terrestres."

    elif category == "metabarcoding_amplicons":
        if re.search(r"\b(primer|bias|mock|v4|v3-v4)\b", text):
            return "Evalúa sesgo de primers y optimización de flujos de trabajo en secuenciación 16S/ITS."
        elif re.search(r"\b(dada2|asv|denois)\b", text):
            return "Mejoras o recomendaciones metodológicas en obtención de ASVs con DADA2 o filtros de quimeras."
        elif is_benchmark:
            return "Benchmark comparativo de pipelines de análisis para amplicones (ASVs vs OTUs)."
        return "Novedades metodológicas en metabarcoding y perfiles taxonómicos por marcadores (16S/ITS)."

    elif category == "shotgun_illumina":
        if is_tool:
            return "Nuevo software para perfilado taxonómico o funcional ultra-rápido en metagenomas de short-reads."
        elif re.search(r"\b(k-mer|kmer|sketch|sourmash)\b", text):
            return "Usa hashing/k-mers para indexación y comparación eficiente de muestras de ADN total."
        return "Metodología para procesar y cuantificar datos de secuenciación de ADN total Illumina."

    elif category == "mags_binning":
        if is_tool:
            return "Nuevo binador o método de ensamblado para maximizar recuperación de MAGs de alta calidad."
        elif re.search(r"\b(checkm|quality|contamination|completeness)\b", text):
            return "Criterios y herramientas para control de calidad, completitud y desreplicación de MAGs."
        return "Avances en ensamblado metagenómico y reconstrucción de genomas no cultivados."

    elif category == "long_reads":
        if re.search(r"\b(hybrid|polishing|short and long)\b", text):
            return "Aprovecha combinación Nanopore/PacBio con Illumina para resolver regiones repetitivas y plásmidos."
        return "Aplicación o pipeline de secuenciación por long-reads para resolución estructural de comunidades."

    elif category == "ai_sequence_models":
        if re.search(r"\b(foundation model|transformer|llm|esm|dnabert)\b", text):
            return "Aplica modelos de lenguaje biológicos (transformers/embeddings) para minería de secuencias."
        return "Uso de Deep Learning o IA para clasificación y anotación genómica sin alineamiento clásico."

    elif category == "pipelines_software":
        if re.search(r"\b(nextflow|nf-core|snakemake)\b", text):
            return "Pipeline reproducible listo para producción en Nextflow o Snakemake para análisis ómicos."
        return "Nueva herramienta computacional de alto rendimiento (Rust/C++/Python) para bioinformática."

    elif category == "virome_phages":
        return "Identificación y caracterización de fagos, profagos o elementos genéticos móviles en microbiomas."

    elif category == "biostats_ecology":
        return "Modelado estadístico robusto de datos composicionales y abundancia diferencial en metagenómica."

    # General fallback
    if is_tool:
        return "Presenta una nueva herramienta computacional y validación experimental para metagenómica."
    elif is_benchmark:
        return "Benchmark y evaluación comparativa de métodos relevantes para el análisis bioinformático."
    elif is_review:
        return "Revisión exhaustiva del estado del arte, desafíos actuales y buenas prácticas."
    return "Desarrollo metodológico con potencial aplicación a tu flujo de trabajo de bioinformática ambiental."


def generate_tweet_draft(title: str, url: str, category: str, why_relevant: str, authors: str = "", journal: str = "") -> str:
    """
    Generates a concise, tweet-ready draft with title, highlight, link, and hashtags.
    """
    # Pick hashtags based on category
    hashtags = ["#Metagenomics", "#Bioinformatics"]
    if category == "environmental_soil":
        hashtags.extend(["#SoilMicrobiome", "#MicrobialEcology"])
    elif category == "metabarcoding_amplicons":
        hashtags.extend(["#16S", "#Metabarcoding"])
    elif category == "shotgun_illumina":
        hashtags.extend(["#ShotgunMetagenomics", "#Illumina"])
    elif category == "mags_binning":
        hashtags.extend(["#MAGs", "#Genomics"])
    elif category == "long_reads":
        hashtags.extend(["#Nanopore", "#LongReads"])
    elif category == "ai_sequence_models":
        hashtags.extend(["#GenomicAI", "#DeepLearning"])
    elif category == "pipelines_software":
        hashtags.extend(["#Nextflow", "#OpenScience"])
        
    tag_str = " ".join(hashtags[:4])
    
    # Format
    journal_str = f" ({journal})" if journal else ""
    draft = f"📄 {title}{journal_str}\n\n💡 {why_relevant}\n\n🔗 {url}\n\n{tag_str}"
    
    # If too long, trim title
    if len(draft) > 280:
        max_title_len = max(50, len(title) - (len(draft) - 275))
        short_title = title[:max_title_len].rsplit(" ", 1)[0] + "..."
        draft = f"📄 {short_title}{journal_str}\n\n💡 {why_relevant}\n\n🔗 {url}\n\n{tag_str}"
        
    return draft
