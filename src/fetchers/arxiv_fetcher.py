"""
arXiv Fetcher.
Retrieves recent preprints in Genomics (q-bio.GN), Quantitative Methods (q-bio.QM),
and Computational Engineering / AI (cs.CE) via the arXiv API.
"""

import requests
import xml.etree.ElementTree as ET
from typing import List, Dict, Any

ARXIV_API = "http://export.arxiv.org/api/query"


def fetch_arxiv_papers(max_results: int = 15) -> List[Dict[str, Any]]:
    # Search for genomic foundation models, metagenomics, and sequence embeddings
    query = 'cat:q-bio.GN AND (all:"metagenom" OR all:"microbiome" OR all:"foundation model" OR all:"transformer")'
    params = {
        "search_query": query,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": max_results
    }
    
    papers = []
    try:
        resp = requests.get(ARXIV_API, params=params, timeout=15)
        if resp.status_code != 200:
            return []
            
        root = ET.fromstring(resp.content)
        ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
        
        for entry in root.findall("atom:entry", ns):
            arxiv_id = entry.find("atom:id", ns).text.strip()
            title = entry.find("atom:title", ns).text.strip().replace("\n", " ")
            summary = entry.find("atom:summary", ns).text.strip().replace("\n", " ")
            published = entry.find("atom:published", ns).text.strip()[:10]
            
            authors = []
            for author in entry.findall("atom:author", ns):
                name = author.find("atom:name", ns).text.strip()
                authors.append(name)
                
            clean_id = arxiv_id.split("/abs/")[-1]
            doi = f"10.48550/arXiv.{clean_id}"
            url = f"https://arxiv.org/abs/{clean_id}"
            
            papers.append({
                "id": f"arxiv:{clean_id}",
                "doi": doi,
                "title": title,
                "abstract": summary,
                "authors": ", ".join(authors[:5]),
                "journal": "arXiv (q-bio)",
                "published_date": published,
                "url": url,
                "source": "arxiv",
                "metadata": {"arxiv_id": clean_id}
            })
    except Exception as e:
        print(f"Error fetching from arXiv: {e}")
        
    return papers
