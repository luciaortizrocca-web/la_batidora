"""
Summarizer Engine.
Produces a punchy 1-line reason ("Por qué te interesa") in Spanish,
specialized for environmental niches and bioinformatics methods.
"""

import re
from typing import Dict, Any


def generate_why_relevant(title: str, abstract: str, category: str, primary_match_terms: list = None) -> str:
    text = f"{title}. {abstract}".lower()
    
    is_tool = bool(re.search(r"\b(we present|we developed|we introduce|we propose|a new tool|a novel pipeline|software package|algorithm|open-source)\b", text))
    is_benchmark = bool(re.search(r"\b(benchmark|comparison|evaluated|benchmarking|systematic evaluation|performance of)\b", text))
    
    # 1. Suelo
    if category == "suelo":
        if re.search(r"\b(denitrif|n2o|nitrous oxide|nitrogen)\b", text):
            return "Evidencia clave sobre comunidades desnitrificantes y emisiones de N2O en suelos."
        elif re.search(r"\b(methanog|mcra|methane)\b", text):
            return "Perfilado y bases de referencia para arqueas metanógenas (gen mcrA)."
        elif re.search(r"\b(rhizosphere|root)\b", text):
            return "Estructura y dinámica funcional del microbioma en la rizósfera bajo manejo o estrés."
        elif re.search(r"\b(verrucomicrobi|chthoniobacter)\b", text):
            return "Aportes sobre ecología de Verrucomicrobia y degradación de polímeros en suelos."
        elif re.search(r"\b(drought|climate|warming)\b", text):
            return "Impacto del estrés hídrico o cambio climático sobre el microbioma edáfico."
        elif is_tool:
            return "Nueva metodología o software optimizado para metagenómica de suelos."
        return "Dinámica comunitaria y ciclos biogeoquímicos en suelos y pastizales."

    # 2. Océano / Marino
    elif category == "oceano_marino":
        if re.search(r"\b(coral|reef)\b", text):
            return "Microbioma de arrecifes de coral y respuestas a variaciones térmicas/ambientales."
        elif re.search(r"\b(pelagic|open ocean|tara)\b", text):
            return "Estructura de comunidades microbianas y fotoautótrofas en aguas oceánicas abiertas."
        elif re.search(r"\b(deep sea|hydrothermal)\b", text):
            return "Adaptaciones metabólicas y genómicas en ambientes marinos profundos y extremos."
        return "Metagenómica marina: diversidad funcional y biogeoquímica en aguas oceánicas."

    # 3. Sedimentos
    elif category == "sedimentos":
        if re.search(r"\b(anoxic|sulfate|methan)\b", text):
            return "Metabolismo anaerobio, sulfato-reducción y metanogénesis en sedimentos anóxicos."
        elif re.search(r"\b(coastal|estuar)\b", text):
            return "Composición comunitaria en sedimentos estuarinos y zonas de transición intermareal."
        elif re.search(r"\b(benthic|benthos)\b", text):
            return "Ecología bentónica y flujo de nutrientes mediado por microorganismos sedimentarios."
        return "Dinámica de comunidades microbianas en sedimentos y fondos acuáticos."

    # 4. Agua no oceánica / Dulce
    elif category == "agua_dulce":
        if re.search(r"\b(river|stream|fluvial)\b", text):
            return "Variación espacio-temporal del microbioma y resistoma en sistemas fluviales."
        elif re.search(r"\b(lake|lagoon|eutroph)\b", text):
            return "Monitoreo de floraciones algales y ensamblaje microbiano en lagos y lagunas."
        elif re.search(r"\b(groundwater|aquifer)\b", text):
            return "Metagenómica de aguas subterráneas y acuíferos profundos."
        return "Diversidad microbiana y calidad biológica en aguas continentales y humedales."

    # 5. Metabarcoding
    elif category == "metabarcoding_amplicons":
        if re.search(r"\b(primer|bias|v4|v3-v4)\b", text):
            return "Evaluación de sesgos de primers y optimización de flujos 16S/ITS."
        elif re.search(r"\b(dada2|asv|denois|qiime)\b", text):
            return "Mejoras metodológicas para inferencia de ASVs con DADA2 o QIIME 2."
        elif is_benchmark:
            return "Benchmark comparativo de pipelines de amplicones y bases de datos taxonómicas."
        return "Novedades metodológicas y analíticas en secuenciación por metabarcoding (16S/ITS)."

    # 6. Shotgun Illumina
    elif category == "shotgun_illumina":
        if is_tool:
            return "Software de alta velocidad para perfilado taxonómico o funcional en short-reads."
        elif re.search(r"\b(k-mer|kmer|sketch)\b", text):
            return "Uso de k-mers y bocetos genómicos para indexación masiva de muestras de ADN total."
        return "Metodología y aplicaciones de secuenciación metagenómica shotgun con Illumina."

    # 7. MAGs & Binning
    elif category == "mags_binning":
        if is_tool:
            return "Nuevo algoritmo de binning para aumentar recuperación de MAGs de alta completitud."
        elif re.search(r"\b(checkm|quality|contamination)\b", text):
            return "Criterios rigurosos y herramientas para control de calidad y desreplicación de MAGs."
        return "Avances en ensamblado metagenómico y recuperación de genomas de no cultivados."

    # 8. Long-reads
    elif category == "long_reads":
        if re.search(r"\b(hybrid|polishing)\b", text):
            return "Estrategias híbridas Nanopore/PacBio con Illumina para resolver genomas complejos."
        return "Metagenómica con lecturas largas (ONT/PacBio) para cierre de genomas y plásmidos."

    # 9. IA Genómica
    elif category == "ai_sequence_models":
        if re.search(r"\b(foundation model|transformer|llm|esm|dnabert)\b", text):
            return "Aplica transformers biológicos y foundation models genómicos al análisis de secuencias."
        return "Deep Learning y representaciones neuronales para minería y clasificación genómica."

    # 10. Pipelines
    elif category == "pipelines_software":
        if re.search(r"\b(nextflow|nf-core|snakemake)\b", text):
            return "Workflow reproducible listo para producción en Nextflow o Snakemake."
        return "Nueva herramienta bioinformática de código abierto de alto rendimiento computacional."

    if is_tool:
        return "Presenta una nueva herramienta bioinformática con código disponible."
    elif is_benchmark:
        return "Benchmark comparativo de metodologías metagenómicas."
    return "Artículo de interés reciente en genómica y bioinformática ambiental."
