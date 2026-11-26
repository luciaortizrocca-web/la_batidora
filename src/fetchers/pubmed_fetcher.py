"""
Europe PMC / PubMed Fetcher.
Retrieves recent peer-reviewed articles in metagenomics, soil microbiome,
amplicon sequencing, and bioinformatics from Europe PMC REST API.
"""

import requests
import datetime
from typing import List, Dict, Any

EUROPE_PMC_API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

# Targeted queries matching the user's research interests
QUERY_TEMPLATES = [
    '(TITLE_ABS:"soil microbiome" OR TITLE_ABS:"rhizosphere" OR TITLE_ABS:"denitrification" OR TITLE_ABS:"methanogen" OR TITLE_ABS:"mcrA") AND (SRC:MED OR SRC:PMC)',
    '(TITLE_ABS:"metagenome-assembled genomes" OR TITLE_ABS:"MAGs binning" OR TITLE_ABS:"16S rRNA amplicon" OR TITLE_ABS:"metabarcoding") AND (SRC:MED OR SRC:PMC)',
    '(TITLE_ABS:"shotgun metagenomics" OR TITLE_ABS:"Nanopore metagenomics" OR TITLE_ABS:"long-read metagenomics" OR TITLE_ABS:"genomic foundation model") AND (SRC:MED OR SRC:PMC)',
    'JOURNAL:"Microbiome" OR JOURNAL:"The ISME Journal" OR JOURNAL:"Nature Methods" OR JOURNAL:"Bioinformatics"'
]


def fetch_pubmed_papers(max_per_query: int = 15) -> List[Dict[str, Any]]:
    papers = []
    seen_ids = set()
    current_year = datetime.date.today().year
    
    for query in QUERY_TEMPLATES:
        # Filter for recent years (e.g. >= 2025 or current)
        full_query = f"({query}) AND (PUB_YEAR:[{current_year - 1} TO {current_year}]) sort_date:y"
        params = {
            "query": full_query,
            "format": "json",
            "resultType": "core",
            "pageSize": max_per_query
        }
        
        try:
            resp = requests.get(EUROPE_PMC_API, params=params, timeout=15)
            if resp.status_code != 200:
                continue
                
            data = resp.json()
            result_list = data.get("resultList", {}).get("result", [])
            
            for item in result_list:
                pmid = item.get("pmid") or item.get("id")
                doi = item.get("doi")
                paper_id = f"doi:{doi}" if doi else f"pmid:{pmid}"
                
                if paper_id in seen_ids:
                    continue
                seen_ids.add(paper_id)
                
                title = item.get("title", "").strip().rstrip(".")
                abstract = item.get("abstractText", "").strip()
                journal = item.get("journalTitle") or item.get("journalInfo", {}).get("journal", {}).get("title", "")
                authors = item.get("authorString", "")
                pub_date = item.get("firstPublicationDate") or item.get("pubYear", "")
                
                url = f"https://doi.org/{doi}" if doi else f"https://europepmc.org/article/MED/{pmid}"
                
                if title:
                    papers.append({
                        "id": paper_id,
                        "doi": doi,
                        "title": title,
                        "abstract": abstract,
                        "authors": authors,
                        "journal": journal or "Peer-Reviewed",
                        "published_date": str(pub_date),
                        "url": url,
                        "source": "pubmed",
                        "metadata": {
                            "pmid": pmid,
                            "citedByCount": item.get("citedByCount", 0)
                        }
                    })
        except Exception as e:
            print(f"Error querying Europe PMC: {e}")
            
    return papers
