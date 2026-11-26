"""
Citation & Zotero Export Engine.
Generates APA 7th edition citations, BibTeX, and RIS files for direct Zotero import.
"""

import re
from typing import Dict, Any, List


def format_apa(paper: Dict[str, Any]) -> str:
    """
    Formats paper reference in APA (7th Edition) style.
    Example:
    Smith, J. A., & Garcia, M. (2026). Title of paper. Journal Name. https://doi.org/10.1016/...
    """
    raw_authors = paper.get("authors", "")
    title = paper.get("title", "").strip().rstrip(".")
    journal = paper.get("journal", "").strip()
    pub_date = paper.get("published_date", "")
    doi = paper.get("doi", "")
    url = paper.get("url", "")
    
    # Extract year
    year = "2026"
    if pub_date:
        year_match = re.search(r"\b(19\d\d|20\d\d)\b", str(pub_date))
        if year_match:
            year = year_match.group(1)

    # Format authors
    authors_formatted = format_author_list_apa(raw_authors)
    
    # DOI or URL
    link_str = f"https://doi.org/{doi}" if doi else (url if url else "")
    
    journal_str = f"*{journal}*" if journal else ""
    
    parts = [authors_formatted, f"({year}).", f"{title}."]
    if journal_str:
        parts.append(f"{journal_str}.")
    if link_str:
        parts.append(link_str)
        
    return " ".join([p for p in parts if p]).strip()


def format_author_list_apa(raw_authors: str) -> str:
    if not raw_authors or raw_authors.lower() in ("zotero collection", "unknown"):
        return "Anónimo"
        
    # Split by comma or semicolon
    authors = [a.strip() for a in re.split(r"[,;]\s*", raw_authors) if a.strip()]
    if not authors:
        return "Anónimo"
        
    formatted = []
    for a in authors[:7]:  # Up to 7 authors in standard APA list
        # If already "Lastname, F. M."
        if "," in a:
            parts = a.split(",", 1)
            last = parts[0].strip()
            first = parts[1].strip()
            initials = " ".join([f"{name[0]}." for name in first.split() if name])
            formatted.append(f"{last}, {initials}".strip(", "))
        else:
            names = a.split()
            if len(names) == 1:
                formatted.append(names[0])
            else:
                last = names[-1]
                initials = " ".join([f"{name[0]}." for name in names[:-1] if name])
                formatted.append(f"{last}, {initials}".strip(", "))

    if len(authors) > 7:
        formatted.append("et al.")

    if len(formatted) == 1:
        return formatted[0]
    elif len(formatted) == 2:
        return f"{formatted[0]}, & {formatted[1]}"
    else:
        return ", ".join(formatted[:-1]) + f", & {formatted[-1]}"


def generate_ris(paper: Dict[str, Any]) -> str:
    """
    Generates standard RIS file content for direct import into Zotero.
    """
    lines = ["TY  - JOUR"]
    
    # Title
    lines.append(f"TI  - {paper.get('title', '')}")
    
    # Authors
    raw_authors = paper.get("authors", "")
    if raw_authors:
        for a in re.split(r"[,;]\s*", raw_authors):
            clean_a = a.strip()
            if clean_a:
                lines.append(f"AU  - {clean_a}")
                
    # Journal
    if paper.get("journal"):
        lines.append(f"JO  - {paper['journal']}")
        lines.append(f"T2  - {paper['journal']}")
        
    # Date
    pub_date = paper.get("published_date", "")
    if pub_date:
        year_match = re.search(r"\b(19\d\d|20\d\d)\b", str(pub_date))
        if year_match:
            lines.append(f"PY  - {year_match.group(1)}")
            
    # DOI
    if paper.get("doi"):
        lines.append(f"DO  - {paper['doi']}")
        
    # URL
    if paper.get("url"):
        lines.append(f"UR  - {paper['url']}")
        
    # Abstract
    if paper.get("abstract"):
        lines.append(f"AB  - {paper['abstract']}")
        
    # Keywords / category
    if paper.get("category"):
        lines.append(f"KW  - {paper['category']}")
        lines.append(f"KW  - Metagenomics")
        
    lines.append("ER  - ")
    return "\r\n".join(lines)


def generate_bibtex(paper: Dict[str, Any]) -> str:
    """Generates BibTeX citation string."""
    doi = paper.get("doi", "")
    pid = (doi.replace("/", "_") if doi else paper.get("id", "article")).replace(":", "_")
    
    year = "2026"
    pub_date = paper.get("published_date", "")
    if pub_date:
        year_match = re.search(r"\b(19\d\d|20\d\d)\b", str(pub_date))
        if year_match:
            year = year_match.group(1)
            
    return f"""@article{{{pid},
  title = {{{paper.get('title', '')}}},
  author = {{{paper.get('authors', '')}}},
  journal = {{{paper.get('journal', '')}}},
  year = {{{year}}},
  doi = {{{doi}}},
  url = {{{paper.get('url', '')}}}
}}"""


def generate_coins(paper: Dict[str, Any]) -> str:
    """
    Generates OpenURL / COinS metadata string for Zotero Connector browser extension.
    Zotero Connector automatically detects <span class="Z3988" title="..."> tags on the page.
    """
    import urllib.parse
    params = [
        ("url_ver", "Z39.88-2004"),
        ("ctx_ver", "Z39.88-2004"),
        ("rfr_id", "info:sid/zotero.org:2"),
        ("rft_val_fmt", "info:ofi/fmt:kev:mtx:journal"),
        ("rft.genre", "article"),
        ("rft.atitle", paper.get("title", "")),
        ("rft.jtitle", paper.get("journal", "")),
        ("rft.date", str(paper.get("published_date", "2026"))[:4]),
    ]
    if paper.get("doi"):
        params.append(("rft_id", f"info:doi/{paper['doi']}"))
    if paper.get("url"):
        params.append(("rft_id", paper["url"]))
        
    raw_authors = paper.get("authors", "")
    if raw_authors:
        for a in re.split(r"[,;]\s*", raw_authors)[:5]:
            if a.strip():
                params.append(("rft.au", a.strip()))
                
    return urllib.parse.urlencode(params)
