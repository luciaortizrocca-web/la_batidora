"""
NCBI PubMed Fetcher.
Retrieves recent peer-reviewed articles (2026) in Suelo, Océano/Marino, Sedimentos,
Agua Dulce, Amplicones, Shotgun e IA directamente desde NCBI E-utilities.
"""

import requests
import datetime
import xml.etree.ElementTree as ET
from typing import List, Dict, Any

NCBI_ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
NCBI_ESUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
NCBI_EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

QUERY_TERMS = [
    '(soil[Title/Abstract] AND (microbiome[Title/Abstract] OR metagenom*[Title/Abstract] OR rhizosphere[Title/Abstract] OR denitrification[Title/Abstract] OR "nitrous oxide"[Title/Abstract] OR methanogen*[Title/Abstract] OR mcrA[Title/Abstract]))',
    '((marine[Title/Abstract] OR ocean[Title/Abstract] OR seawater[Title/Abstract] OR "coral reef"[Title/Abstract]) AND (metagenom*[Title/Abstract] OR microbiome[Title/Abstract]))',
    '(sediment*[Title/Abstract] AND (metagenom*[Title/Abstract] OR microbiome[Title/Abstract] OR benthic[Title/Abstract]))',
    '((freshwater[Title/Abstract] OR river*[Title/Abstract] OR lake*[Title/Abstract] OR groundwater[Title/Abstract] OR wetland*[Title/Abstract]) AND (metagenom*[Title/Abstract] OR microbiome[Title/Abstract]))',
    '("metagenome-assembled genomes"[Title/Abstract] OR "MAGs"[Title/Abstract] OR "binning"[Title/Abstract] OR "metabarcoding"[Title/Abstract] OR "16S rRNA"[Title/Abstract] OR DADA2[Title/Abstract])',
    '("shotgun metagenomics"[Title/Abstract] OR "Nanopore metagenomics"[Title/Abstract] OR "long-read metagenomics"[Title/Abstract] OR "PacBio HiFi"[Title/Abstract])',
    '("genomic foundation model"[Title/Abstract] OR "biological language model"[Title/Abstract] OR "DNA language model"[Title/Abstract] OR ("deep learning"[Title/Abstract] AND metagenom*[Title/Abstract]))',
    '("Microbiome"[Journal] OR "The ISME journal"[Journal] OR "Nature methods"[Journal] OR "Bioinformatics"[Journal]) AND (metagenom* OR microbiome OR sequencing)'
]


def fetch_pubmed_papers(max_total: int = 60) -> List[Dict[str, Any]]:
    papers = []
    seen_ids = set()
    current_year = datetime.date.today().year

    for term in QUERY_TERMS:
        full_query = f"{term} AND (\"{current_year}/01/01\"[Date - Publication] : \"3000\"[Date - Publication])"
        params = {
            "db": "pubmed",
            "term": full_query,
            "retmode": "json",
            "retmax": 15,
            "sort": "pub_date"
        }
        try:
            r = requests.get(NCBI_ESEARCH_URL, params=params, timeout=12)
            if r.status_code != 200:
                continue
            id_list = r.json().get("esearchresult", {}).get("idlist", [])
            new_ids = [pid for pid in id_list if pid not in seen_ids]
            if not new_ids:
                continue

            for pid in new_ids:
                seen_ids.add(pid)

            # Fetch summaries
            sum_r = requests.get(
                NCBI_ESUMMARY_URL,
                params={"db": "pubmed", "id": ",".join(new_ids), "retmode": "json"},
                timeout=12
            )
            if sum_r.status_code != 200:
                continue

            results = sum_r.json().get("result", {})
            for pid in new_ids:
                item = results.get(pid, {})
                title = item.get("title", "").strip().rstrip(".")
                if not title:
                    continue

                journal = item.get("source", "Peer-Reviewed Journal")
                pubdate = item.get("pubdate", str(current_year))
                
                doi = None
                for art in item.get("articleids", []):
                    if art.get("idtype") == "doi":
                        doi = art.get("value")
                        break

                authors = []
                for auth in item.get("authors", []):
                    if "name" in auth:
                        authors.append(auth["name"])
                author_str = ", ".join(authors[:5])

                url = f"https://doi.org/{doi}" if doi else f"https://pubmed.ncbi.nlm.nih.gov/{pid}/"
                paper_id = f"doi:{doi}" if doi else f"pmid:{pid}"

                papers.append({
                    "id": paper_id,
                    "doi": doi,
                    "title": title,
                    "abstract": "",
                    "authors": author_str,
                    "journal": journal,
                    "published_date": pubdate,
                    "url": url,
                    "source": "pubmed",
                    "metadata": {"pmid": pid}
                })

                if len(papers) >= max_total:
                    return papers

        except Exception as e:
            print(f"Error querying NCBI: {e}")

    # Fetch abstracts for first 25 papers using efetch
    if papers:
        pmids = [p["metadata"]["pmid"] for p in papers if "metadata" in p and "pmid" in p["metadata"]][:25]
        if pmids:
            try:
                fetch_r = requests.get(
                    NCBI_EFETCH_URL,
                    params={"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"},
                    timeout=15
                )
                if fetch_r.status_code == 200:
                    root = ET.fromstring(fetch_r.content)
                    for article in root.findall(".//PubmedArticle"):
                        pmid_el = article.find(".//MedlineCitation/PMID")
                        if pmid_el is not None and pmid_el.text:
                            cur_pmid = pmid_el.text.strip()
                            abs_el = article.find(".//Abstract/AbstractText")
                            if abs_el is not None and abs_el.text:
                                for p in papers:
                                    if p.get("metadata", {}).get("pmid") == cur_pmid:
                                        p["abstract"] = abs_el.text.strip()
                                        break
            except Exception:
                pass

    return papers
