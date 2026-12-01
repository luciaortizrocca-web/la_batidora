"""
Thematic Fetcher (modo "búsqueda temática").

A diferencia del radar (que busca novedades del año en curso ordenadas por fecha),
este módulo arma bibliografía para un paper concreto:
  - búsquedas específicas agrupadas por tema,
  - desde un año configurable (por defecto 2022),
  - ordenadas por relevancia,
  - con abstracts completos.

También permite importar la lista de referencias de un manuscrito (.docx)
buscando cada referencia por DOI (o por título si no tiene DOI) en OpenAlex.
"""

import re
import time
import zipfile
import requests
from typing import List, Dict, Any, Optional, Tuple

OPENALEX_API = "https://api.openalex.org/works"
HEADERS = {
    "User-Agent": "LaBatidora/2.0 (mailto:luciaortizrocca@gmail.com)",
    "Accept-Encoding": "gzip, deflate",
}

# ---------------------------------------------------------------------------
# Grupos temáticos. Cada clave es el id de categoría que se ve en la pantalla
# (definidas en src/engine/classifier.py con "thematic": True).
# Para adaptar a otro paper: editar estas consultas.
# ---------------------------------------------------------------------------
THEMATIC_QUERIES: Dict[str, List[str]] = {
    "tm_cana": [
        "sugarcane soil microbial community",
        "sugarcane rhizosphere bacterial fungal community",
        "sugarcane straw retention burning soil microbiome",
        "sugarcane 16S ITS amplicon sequencing",
    ],
    "tm_suelo": [
        "soil bacterial fungal community 16S ITS amplicon sequencing",
        "agricultural soil microbiome bacteria fungi diversity",
        "soil mycobiome ITS sequencing",
    ],
    "tm_manejo": [
        "tillage soil microbial community bacteria fungi",
        "crop residue management soil microbiome",
        "conservation agriculture soil bacterial fungal communities",
    ],
    "tm_temporal": [
        "seasonal dynamics soil microbial community",
        "temporal variation soil bacterial fungal communities agricultural",
    ],
    "tm_acoplamiento": [
        "cross-kingdom co-occurrence network bacteria fungi soil",
        "bacterial fungal community coupling procrustes mantel",
        "inter-kingdom interactions bacteria fungi network",
    ],
    "tm_metodos": [
        "SPIEC-EASI microbial network inference",
        "FUNGuild fungal functional guilds",
        "ANCOM-BC differential abundance microbiome",
        "LinDA differential abundance compositional microbiome",
        "ALDEx2 compositional microbiome analysis",
        "beta diversity turnover nestedness microbial communities",
    ],
    "tm_subtropical": [
        "subtropical soil bacterial fungal community",
        "paddy soil bacterial fungal community amplicon sequencing",
        "rice paddy soil microbiome DADA2",
    ],
}

# Reglas para clasificar referencias importadas (orden = prioridad).
THEMATIC_RULES: List[Tuple[str, str]] = [
    ("tm_cana", r"\bsugarcane\b|\bsaccharum\b|\bcaña de azúcar\b"),
    ("tm_acoplamiento", r"cross-kingdom|inter-kingdom|bacterial[- ]fungal|bacteria and fungi|procrustes"),
    ("tm_manejo", r"\btillage\b|\bresidue\w*\b|\bstraw\b|\bburn\w*\b|\bharvest\w*\b|management|conservation agriculture"),
    ("tm_temporal", r"\bseason\w*\b|\btemporal\b|time series"),
    ("tm_metodos", r"network inference|funguild|differential abundance|compositional|nestedness|\bprimer\w*\b|quantitative pcr|real-time pcr|\bqpcr\b|statistical computing"),
    ("tm_subtropical", r"\bsubtropic\w*\b|\btropic\w*\b|\bpaddy\b|\brice\b"),
]
DEFAULT_GROUP = "tm_suelo"


def classify_thematic(title: str, abstract: str = "") -> str:
    text = f"{title} {abstract}".lower()
    for group, pattern in THEMATIC_RULES:
        if re.search(pattern, text):
            return group
    return DEFAULT_GROUP


# ---------------------------------------------------------------------------
# OpenAlex helpers
# ---------------------------------------------------------------------------
def _abstract_from_inverted(inv: Optional[dict]) -> str:
    """Reconstruye el abstract COMPLETO (sin recorte)."""
    if not inv or not isinstance(inv, dict):
        return ""
    positions = [(pos, word) for word, poss in inv.items() for pos in poss]
    positions.sort(key=lambda x: x[0])
    return " ".join(w for _, w in positions)


def _parse_work(item: dict) -> Optional[Dict[str, Any]]:
    title = item.get("title") or ""
    if not title:
        return None
    raw_doi = item.get("doi") or ""
    doi = raw_doi.replace("https://doi.org/", "").lower()
    source = (item.get("primary_location") or {}).get("source") or {}
    authors = [a.get("author", {}).get("display_name") for a in item.get("authorships", [])]
    authors = [a for a in authors if a]
    return {
        "id": f"tematico:{doi if doi else item.get('id', '')}",
        "doi": doi,
        "title": title,
        "abstract": _abstract_from_inverted(item.get("abstract_inverted_index")),
        "authors": ", ".join(authors[:6]) + (" et al." if len(authors) > 6 else ""),
        "journal": source.get("display_name") or "",
        "published_date": item.get("publication_date") or str(item.get("publication_year", "")),
        "url": raw_doi or item.get("id", ""),
        "source": "openalex_tematico",
        "metadata": {
            "openalex_id": item.get("id"),
            "cited_by_count": item.get("cited_by_count", 0),
        },
    }


SELECT_FIELDS = ("id,doi,title,abstract_inverted_index,publication_year,publication_date,"
                 "primary_location,authorships,cited_by_count")


def fetch_thematic_papers(per_query: int = 30, from_year: int = 2022) -> List[Dict[str, Any]]:
    """Corre todas las consultas temáticas. Devuelve papers con 'category' ya asignada."""
    papers, seen = [], set()
    for group, queries in THEMATIC_QUERIES.items():
        for q in queries:
            params = {
                "search": q,
                "filter": f"from_publication_date:{from_year}-01-01,type:article|preprint|review",
                "sort": "relevance_score:desc",
                "per_page": per_query,
                "select": SELECT_FIELDS,
            }
            try:
                r = requests.get(OPENALEX_API, params=params, headers=HEADERS, timeout=20)
                if r.status_code != 200:
                    print(f"   [!] OpenAlex {r.status_code} para '{q}'")
                    continue
                results = r.json().get("results", [])
            except Exception as e:
                print(f"   [!] Error en '{q}': {e}")
                continue

            added = 0
            for rank, item in enumerate(results):
                p = _parse_work(item)
                if not p:
                    continue
                key = p["doi"] or p["id"]
                if key in seen:
                    continue
                seen.add(key)
                p["category"] = group
                p["why_relevant"] = f'Búsqueda temática: "{q}"'
                p["score"] = round(max(1.0, 5.0 - rank * 0.1), 2)
                p["metadata"]["thematic_query"] = q
                papers.append(p)
                added += 1
            print(f"   {group:16s} | {added:3d} nuevos | {q}")
            time.sleep(0.2)
    return papers


# ---------------------------------------------------------------------------
# Referencias de un manuscrito (.docx)
# ---------------------------------------------------------------------------
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s]+", re.IGNORECASE)


def _docx_text(path: str) -> str:
    xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8")
    xml = re.sub(r"</w:p>", "\n", xml)
    return re.sub(r"<[^>]+>", "", xml)


def extract_references(docx_path: str) -> List[str]:
    text = _docx_text(docx_path)
    idx = max(text.rfind("References"), text.rfind("REFERENCES"), text.rfind("Referencias"))
    if idx < 0:
        return []
    refs = []
    for raw in text[idx:].split("\n")[1:]:
        line = raw.strip()
        if re.match(r"^(Supplementary|Table\s+S|Figure\s+S|Appendix)", line, re.IGNORECASE):
            break
        if len(line) > 40:
            refs.append(line)
    return refs


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def fetch_reference_papers(docx_path: str, label: str = "short communication") -> Tuple[List[Dict[str, Any]], List[str]]:
    """Busca cada referencia en OpenAlex. Devuelve (encontrados, no_encontrados)."""
    found, missing = [], []
    for ref in extract_references(docx_path):
        work = None
        m = DOI_RE.search(ref)
        if m:
            doi = m.group(0).rstrip(".,;)").lower()
            try:
                r = requests.get(f"{OPENALEX_API}/doi:{doi}", params={"select": SELECT_FIELDS},
                                 headers=HEADERS, timeout=20)
                if r.status_code == 200:
                    work = r.json()
            except Exception:
                pass
        if work is None:
            # Búsqueda por texto: solo se acepta si el título encontrado está dentro de la referencia
            try:
                r = requests.get(OPENALEX_API, params={"search": ref[:300], "per_page": 3,
                                                       "select": SELECT_FIELDS},
                                 headers=HEADERS, timeout=20)
                if r.status_code == 200:
                    for cand in r.json().get("results", []):
                        t = cand.get("title") or ""
                        if t and len(_norm(t)) > 20 and _norm(t) in _norm(ref):
                            work = cand
                            break
            except Exception:
                pass

        p = _parse_work(work) if work else None
        if not p:
            missing.append(ref)
            continue
        p["category"] = classify_thematic(p["title"], p["abstract"])
        p["why_relevant"] = f"Citado en tu {label}"
        p["score"] = 5.0
        p["source"] = "referencias_manuscrito"
        p["metadata"]["cited_in"] = label
        found.append(p)
        time.sleep(0.2)
    return found, missing
