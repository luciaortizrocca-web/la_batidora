"""
bioRxiv Fetcher.
Retrieves recent preprints in Bioinformatics, Genomics, Microbiology, and Ecology using the bioRxiv API.
"""

import requests
import datetime
from typing import List, Dict, Any

BIORXIV_API_URL = "https://api.biorxiv.org/details/biorxiv/{start_date}/{end_date}/{cursor}"

RELEVANT_SECTIONS = {"bioinformatics", "genomics", "microbiology", "evolutionary biology", "ecology", "synthetic biology"}


def fetch_biorxiv_papers(days_back: int = 10, max_papers: int = 40) -> List[Dict[str, Any]]:
    today = datetime.date.today()
    start = today - datetime.timedelta(days=days_back)
    start_str = start.strftime("%Y-%m-%d")
    end_str = today.strftime("%Y-%m-%d")
    
    papers = []
    cursor = 0
    
    # Query up to 3 pages (90 papers) to filter for relevant categories
    for _ in range(3):
        url = BIORXIV_API_URL.format(start_date=start_str, end_date=end_str, cursor=cursor)
        try:
            resp = requests.get(url, timeout=15)
            if resp.status_code != 200:
                break
                
            data = resp.json()
            collection = data.get("collection", [])
            if not collection:
                break
                
            for item in collection:
                category = item.get("category", "").lower()
                title = item.get("title", "").strip()
                abstract = item.get("abstract", "").strip()
                
                # Filter for relevant subject areas or keywords in title/abstract
                is_bio_cat = category in RELEVANT_SECTIONS
                has_meta_kw = any(w in (title + " " + abstract).lower() for w in [
                    "metagenom", "microbiome", "microbiota", "16s", "amplicon", "sequencing",
                    "nanopore", "pacbio", "binning", "mags", "soil", "rhizosphere", "denitrif",
                    "deep learning", "foundation model", "nextflow", "pipeline", "bioinformatics"
                ])
                
                if not (is_bio_cat or has_meta_kw):
                    continue
                    
                doi = item.get("doi", "").strip()
                authors = item.get("authors", "").strip()
                date = item.get("date", end_str)
                
                paper_url = f"https://doi.org/{doi}" if doi else f"https://www.biorxiv.org/content/{doi}v1"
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
                    return papers
                    
            cursor += len(collection)
            if len(collection) < 30:
                break
                
        except Exception as e:
            print(f"Error fetching from bioRxiv: {e}")
            break
            
    return papers
