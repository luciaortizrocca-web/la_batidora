"""
bioRxiv Fetcher.
Retrieves recent preprints in Bioinformatics, Genomics, and Microbiology using the bioRxiv API.
"""

import requests
import datetime
from typing import List, Dict, Any

BIORXIV_API_URL = "https://api.biorxiv.org/details/biorxiv/{start_date}/{end_date}/{cursor}"

RELEVANT_SECTIONS = {"bioinformatics", "genomics", "microbiology", "evolutionary biology", "ecology"}


def fetch_biorxiv_papers(days_back: int = 14, max_papers: int = 40) -> List[Dict[str, Any]]:
    today = datetime.date.today()
    start = today - datetime.timedelta(days=days_back)
    start_str = start.strftime("%Y-%m-%d")
    end_str = today.strftime("%Y-%m-%d")
    
    url = BIORXIV_API_URL.format(start_date=start_str, end_date=end_str, cursor=0)
    papers = []
    
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            print(f"bioRxiv API returned HTTP {resp.status_code}")
            return []
            
        data = resp.json()
        collection = data.get("collection", [])
        
        for item in collection:
            category = item.get("category", "").lower()
            # Filter for relevant subject areas
            if category and category not in RELEVANT_SECTIONS:
                continue
                
            title = item.get("title", "").strip()
            abstract = item.get("abstract", "").strip()
            doi = item.get("doi", "").strip()
            authors = item.get("authors", "").strip()
            date = item.get("date", end_str)
            
            paper_url = f"https://doi.org/{doi}" if doi else f"https://www.biorxiv.org/content/{item.get('biorxiv_doi', '')}"
            paper_id = f"biorxiv:{doi}" if doi else f"biorxiv:{title[:30]}"
            
            papers.append({
                "id": paper_id,
                "doi": doi,
                "title": title,
                "abstract": abstract,
                "authors": authors,
                "journal": f"bioRxiv ({category.title() if category else 'Preprint'})",
                "published_date": date,
                "url": paper_url,
                "source": "biorxiv",
                "metadata": {
                    "server": "biorxiv",
                    "category": category,
                    "version": item.get("version", "1")
                }
            })
            
            if len(papers) >= max_papers:
                break
                
    except Exception as e:
        print(f"Error fetching from bioRxiv: {e}")
        
    return papers
