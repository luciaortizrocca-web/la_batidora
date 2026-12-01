"""
OpenAlex Fetcher (Consensus & Academic Search Backbone).
Queries OpenAlex API for recent 2026 literature across specific environmental niches:
Suelos, Océano/Marino, Sedimentos, Agua Dulce, Amplicones, Shotgun, MAGs e IA.
"""

import os
import requests
import datetime
from typing import List, Dict, Any

OPENALEX_API = "https://api.openalex.org/works"

TARGET_QUERIES = [
    "soil microbiome metagenomics",
    "rhizosphere metagenomics denitrification",
    "marine seawater ocean metagenomics",
    "sediment microbiome metagenomics benthic",
    "freshwater river lake metagenomics",
    "16S rRNA amplicon metabarcoding DADA2",
    "shotgun metagenomics illumina k-mers",
    "metagenome-assembled genomes MAGs binning",
    "nanopore long-read metagenomics",
    "genomic foundation model DNA transformer"
]


def fetch_openalex_papers(max_per_query: int = 6) -> List[Dict[str, Any]]:
    papers = []
    seen_dois = set()
    current_year = datetime.date.today().year

    headers = {
        "User-Agent": "LaBatidora/2.0 (mailto:luciaortizrocca@gmail.com)"
    }
    api_key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    for q in TARGET_QUERIES:
        params = {
            "filter": f"title_and_abstract.search:{q},publication_year:{current_year},type:article|preprint",
            "sort": "relevance_score:desc",
            "per_page": max_per_query,
            "select": "id,doi,title,abstract_inverted_index,publication_year,publication_date,primary_location,authorships",
            "mailto": "luciaortizrocca@gmail.com"
        }

        try:
            r = requests.get(OPENALEX_API, params=params, headers=headers, timeout=12)
            if r.status_code != 200:
                continue

            results = r.json().get("results", [])
            for item in results:
                raw_doi = item.get("doi")
                clean_doi = raw_doi.replace("https://doi.org/", "") if raw_doi else ""
                
                if clean_doi and clean_doi in seen_dois:
                    continue
                if clean_doi:
                    seen_dois.add(clean_doi)

                title = item.get("title", "")
                if not title:
                    continue

                # Reconstruct abstract from inverted index if present
                abstract = ""
                inv_index = item.get("abstract_inverted_index")
                if inv_index and isinstance(inv_index, dict):
                    word_positions = []
                    for word, positions in inv_index.items():
                        for pos in positions:
                            word_positions.append((pos, word))
                    word_positions.sort(key=lambda x: x[0])
                    abstract = " ".join([w[1] for w in word_positions[:120]])

                # Journal / Source
                source = item.get("primary_location", {}).get("source", {})
                journal = source.get("display_name") if source else "Academic Journal"

                # Authors
                authors = []
                for auth in item.get("authorships", []):
                    name = auth.get("author", {}).get("display_name")
                    if name:
                        authors.append(name)
                author_str = ", ".join(authors[:5])

                pub_date = item.get("publication_date") or str(current_year)
                url = item.get("doi") or f"https://openalex.org/{item.get('id', '')}"
                paper_id = f"openalex:{clean_doi if clean_doi else item.get('id', '')}"

                papers.append({
                    "id": paper_id,
                    "doi": clean_doi,
                    "title": title,
                    "abstract": abstract,
                    "authors": author_str,
                    "journal": journal,
                    "published_date": pub_date,
                    "url": url,
                    "source": "openalex",
                    "metadata": {"openalex_id": item.get("id")}
                })

        except Exception as e:
            print(f"Error querying OpenAlex for '{q}': {e}")

    return papers
