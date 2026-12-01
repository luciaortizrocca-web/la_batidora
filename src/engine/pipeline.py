"""
End-to-end Pipeline with OpenAlex, PubMed, bioRxiv, and arXiv.
"""

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import sqlite3
from typing import Dict, Any, List

from src.data.database import init_db, upsert_paper, get_stats, get_connection
from src.engine.zotero_ingest import extract_zotero_profile, PROFILE_OUTPUT, find_zotero_db
from src.engine.classifier import classify_paper
from src.engine.summarizer import generate_why_relevant
from src.engine.scorer import PaperScorer, compute_feedback_weights
from src.fetchers.openalex_fetcher import fetch_openalex_papers
from src.fetchers.pubmed_fetcher import fetch_pubmed_papers
from src.fetchers.biorxiv_fetcher import fetch_biorxiv_papers
from src.fetchers.arxiv_fetcher import fetch_arxiv_papers


def seed_from_zotero(max_items: int = 50) -> List[Dict[str, Any]]:
    zotero_path = find_zotero_db()
    conn = sqlite3.connect(zotero_path)
    cur = conn.cursor()
    
    item_rows = cur.execute("""
        SELECT i.itemID,
               MAX(CASE WHEN f.fieldName = 'title' THEN idv.value END) as title,
               MAX(CASE WHEN f.fieldName = 'abstractNote' THEN idv.value END) as abstract,
               MAX(CASE WHEN f.fieldName IN ('publicationTitle', 'journalAbbreviation') THEN idv.value END) as journal,
               MAX(CASE WHEN f.fieldName = 'url' THEN idv.value END) as url,
               MAX(CASE WHEN f.fieldName = 'DOI' THEN idv.value END) as doi,
               MAX(CASE WHEN f.fieldName = 'date' THEN idv.value END) as pub_date
        FROM items i
        JOIN itemData id ON i.itemID = id.itemID
        JOIN fields f ON id.fieldID = f.fieldID
        JOIN itemDataValues idv ON id.valueID = idv.valueID
        GROUP BY i.itemID
    """).fetchall()
    
    papers = []
    for r in item_rows:
        title = r[1] or ""
        if not title or title.lower().endswith(".pdf") or "google drive" in title.lower() or "your personal research" in title.lower():
            continue
            
        abstract = r[2] or ""
        journal = r[3] or "Zotero Library"
        url = r[4] or (f"https://doi.org/{r[5]}" if r[5] else "")
        doi = r[5] or ""
        date = str(r[6] or "2024")[:10]
        
        paper_id = f"zotero:{doi}" if doi else f"zotero:{r[0]}"
        papers.append({
            "id": paper_id,
            "doi": doi,
            "title": title,
            "abstract": abstract,
            "authors": "Zotero Collection",
            "journal": journal,
            "published_date": date,
            "url": url,
            "source": "zotero",
            "status": "read",
            "metadata": {"zotero_id": r[0]}
        })
        if len(papers) >= max_items:
            break
            
    conn.close()
    return papers


def run_pipeline(include_network: bool = True, seed_zotero: bool = False) -> Dict[str, Any]:
    print("Running Paper Radar discovery pipeline...")
    init_db()
    
    if not os.path.exists(PROFILE_OUTPUT):
        extract_zotero_profile()
        
    scorer = PaperScorer()
    with get_connection() as conn:
        feedback_weights = compute_feedback_weights(conn)
        
    all_raw_papers = []
    
    if seed_zotero:
        print("Seeding Zotero library papers into archive...")
        try:
            z_papers = seed_from_zotero(max_items=50)
            all_raw_papers.extend(z_papers)
        except Exception as e:
            print(f"Notice: Zotero seed skipped ({e})")
            
    if include_network:
        print("[1/4] Fetching from OpenAlex (Consensus & Academic search)...")
        alex_papers = fetch_openalex_papers(max_per_query=6)
        print(f"   OpenAlex returned {len(alex_papers)} papers.")
        all_raw_papers.extend(alex_papers)

        print("[2/4] Fetching peer-reviewed literature from NCBI PubMed...")
        pmc_papers = fetch_pubmed_papers(max_total=50)
        print(f"   PubMed returned {len(pmc_papers)} papers.")
        all_raw_papers.extend(pmc_papers)

        print("[3/4] Fetching preprints from bioRxiv...")
        bx_papers = fetch_biorxiv_papers(days_back=10, max_papers=35)
        print(f"   bioRxiv returned {len(bx_papers)} papers.")
        all_raw_papers.extend(bx_papers)
        
        print("[4/4] Fetching genomics & AI preprints from arXiv...")
        ax_papers = fetch_arxiv_papers(max_results=15)
        print(f"   arXiv returned {len(ax_papers)} papers.")
        all_raw_papers.extend(ax_papers)
        
    print(f"Classifying and scoring {len(all_raw_papers)} papers...")
    new_count = 0
    updated_count = 0
    
    for raw in all_raw_papers:
        title = raw["title"]
        abstract = raw.get("abstract", "")
        
        category, secondary, boost = classify_paper(title, abstract, raw.get("metadata"))
        if category is None:
            if raw.get("source") == "zotero":
                category = "suelo"
            else:
                continue
        raw["category"] = category
        raw["secondary_categories"] = secondary
        
        score = scorer.score_paper(raw, feedback_weights)
        raw["score"] = score
        raw["why_relevant"] = generate_why_relevant(title, abstract, category)
        
        inserted = upsert_paper(raw)
        if inserted:
            new_count += 1
        else:
            updated_count += 1
            
    stats = get_stats()
    print(f"Pipeline complete. New: {new_count}, Updated: {updated_count}. Total in DB: {stats['total']}")
    return {
        "new": new_count,
        "updated": updated_count,
        "stats": stats
    }


if __name__ == "__main__":
    run_pipeline(include_network=True, seed_zotero=False)
