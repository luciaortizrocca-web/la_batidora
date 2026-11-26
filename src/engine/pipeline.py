"""
End-to-end Pipeline.
Orchestrates fetching, classification, summarization, scoring, and storage.
"""

import os
import sys

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import sqlite3
from typing import Dict, Any, List

from src.data.database import init_db, upsert_paper, get_stats, get_connection
from src.engine.zotero_ingest import extract_zotero_profile, PROFILE_OUTPUT, find_zotero_db
from src.engine.classifier import classify_paper
from src.engine.summarizer import generate_why_relevant, generate_tweet_draft
from src.engine.scorer import PaperScorer, compute_feedback_weights
from src.fetchers.biorxiv_fetcher import fetch_biorxiv_papers
from src.fetchers.pubmed_fetcher import fetch_pubmed_papers
from src.fetchers.arxiv_fetcher import fetch_arxiv_papers


def seed_from_zotero(max_items: int = 50) -> List[Dict[str, Any]]:
    """Seeds database with items directly from user's Zotero library as 'read' (Archive)."""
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
            "status": "read",  # Placed in Reading Archive, NOT Inbox!
            "metadata": {"zotero_id": r[0]}
        })
        if len(papers) >= max_items:
            break
            
    conn.close()
    return papers


def run_pipeline(include_network: bool = True, seed_zotero: bool = False) -> Dict[str, Any]:
    """Runs the full paper radar discovery and update pipeline."""
    print("🚀 Initializing Paper Radar pipeline...")
    init_db()
    
    # 1. Ensure Zotero profile is extracted
    if not os.path.exists(PROFILE_OUTPUT):
        print("📖 Extracting research profile from local Zotero...")
        extract_zotero_profile()
        
    scorer = PaperScorer()
    with get_connection() as conn:
        feedback_weights = compute_feedback_weights(conn)
        
    all_raw_papers = []
    
    # 2. Seed from Zotero into 'read' archive if requested
    if seed_zotero:
        print("🌱 Seeding papers from Zotero collection into archive...")
        try:
            z_papers = seed_from_zotero(max_items=50)
            all_raw_papers.extend(z_papers)
            print(f"   Loaded {len(z_papers)} papers from Zotero into archive.")
        except Exception as e:
            print(f"   Notice: Zotero seed skipped ({e})")
            
    # 3. Fetch fresh papers from online sources (default status: 'inbox')
    if include_network:
        print("📚 Fetching recent peer-reviewed articles from NCBI PubMed (2026)...")
        pmc_papers = fetch_pubmed_papers(max_total=50)
        print(f"   PubMed returned {len(pmc_papers)} papers.")
        all_raw_papers.extend(pmc_papers)

        print("🌐 Fetching preprints from bioRxiv (last 10 days)...")
        bx_papers = fetch_biorxiv_papers(days_back=10, max_papers=35)
        print(f"   bioRxiv returned {len(bx_papers)} papers.")
        all_raw_papers.extend(bx_papers)
        
        print("🤖 Fetching genomics & AI preprints from arXiv...")
        ax_papers = fetch_arxiv_papers(max_results=15)
        print(f"   arXiv returned {len(ax_papers)} papers.")
        all_raw_papers.extend(ax_papers)
        
    # 4. Classify, summarize, score, and upsert
    print(f"🔍 Processing and categorizing {len(all_raw_papers)} papers...")
    new_count = 0
    updated_count = 0
    
    for raw in all_raw_papers:
        title = raw["title"]
        abstract = raw.get("abstract", "")
        
        # Classification
        category, secondary, boost = classify_paper(title, abstract, raw.get("metadata"))
        raw["category"] = category
        raw["secondary_categories"] = secondary
        
        # Scoring
        score = scorer.score_paper(raw, feedback_weights)
        raw["score"] = score
        
        # Summaries
        raw["why_relevant"] = generate_why_relevant(title, abstract, category)
        raw["tweet_draft"] = generate_tweet_draft(
            title=title,
            url=raw.get("url", ""),
            category=category,
            why_relevant=raw["why_relevant"],
            journal=raw.get("journal", "")
        )
        
        inserted = upsert_paper(raw)
        if inserted:
            new_count += 1
        else:
            updated_count += 1
            
    stats = get_stats()
    print(f"✨ Pipeline complete! New: {new_count}, Updated: {updated_count}. Total in DB: {stats['total']}")
    return {
        "new": new_count,
        "updated": updated_count,
        "stats": stats
    }


if __name__ == "__main__":
    run_pipeline(include_network=True, seed_zotero=False)
