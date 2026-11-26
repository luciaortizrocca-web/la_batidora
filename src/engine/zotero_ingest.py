"""
Zotero Ingest & Profiler.
Reads the local Zotero SQLite database to learn user interests, key terms,
top journals, and research topics to seed the paper recommendation engine.
"""

import sqlite3
import os
import json
import re
from collections import Counter
from typing import Dict, Any, List

DEFAULT_ZOTERO_PATH = "/home/luchi/snap/zotero-snap/common/Zotero/zotero.sqlite"
FALLBACK_ZOTERO_PATH = os.path.expanduser("~/Zotero/zotero.sqlite")
PROFILE_OUTPUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "zotero_profile.json")

STOPWORDS = {
    "the", "of", "and", "in", "to", "a", "is", "for", "from", "with", "by", "on", "as", "an", "at",
    "that", "this", "which", "are", "be", "or", "it", "we", "were", "using", "used", "study", "studies",
    "de", "en", "el", "la", "los", "las", "y", "para", "por", "con", "un", "una", "del", "al", "se",
    "que", "su", "sus", "sobre", "entre", "main", "pdf", "doi", "org", "http", "https"
}


def find_zotero_db() -> str:
    if os.path.exists(DEFAULT_ZOTERO_PATH):
        return DEFAULT_ZOTERO_PATH
    if os.path.exists(FALLBACK_ZOTERO_PATH):
        return FALLBACK_ZOTERO_PATH
    # search snap directory
    snap_base = os.path.expanduser("~/snap/zotero-snap")
    if os.path.exists(snap_base):
        for root, dirs, files in os.walk(snap_base):
            if "zotero.sqlite" in files:
                return os.path.join(root, "zotero.sqlite")
    raise FileNotFoundError("Could not find zotero.sqlite database.")


def extract_zotero_profile(zotero_path: str = None) -> Dict[str, Any]:
    if not zotero_path:
        zotero_path = find_zotero_db()
        
    conn = sqlite3.connect(zotero_path)
    cur = conn.cursor()
    
    # 1. Fetch tags
    tag_rows = cur.execute("""
        SELECT t.name, COUNT(it.itemID) as cnt
        FROM tags t
        JOIN itemTags it ON t.tagID = it.tagID
        GROUP BY t.tagID
        ORDER BY cnt DESC
    """).fetchall()
    
    tags = {row[0]: row[1] for row in tag_rows}
    
    # 2. Fetch titles, abstracts, journals
    item_rows = cur.execute("""
        SELECT i.itemID,
               MAX(CASE WHEN f.fieldName = 'title' THEN idv.value END) as title,
               MAX(CASE WHEN f.fieldName = 'abstractNote' THEN idv.value END) as abstract,
               MAX(CASE WHEN f.fieldName IN ('publicationTitle', 'journalAbbreviation') THEN idv.value END) as journal
        FROM items i
        JOIN itemData id ON i.itemID = id.itemID
        JOIN fields f ON id.fieldID = f.fieldID
        JOIN itemDataValues idv ON id.valueID = idv.valueID
        GROUP BY i.itemID
    """).fetchall()
    
    titles = []
    abstracts = []
    journals = Counter()
    
    word_counter = Counter()
    bigram_counter = Counter()
    
    for row in item_rows:
        title = row[1] or ""
        abstract = row[2] or ""
        journal = row[3] or ""
        
        # Clean title
        clean_title = re.sub(r"<[^>]+>", "", title).strip()
        if clean_title and not clean_title.lower().endswith(".pdf"):
            titles.append(clean_title)
            
        if abstract:
            clean_abstract = re.sub(r"<[^>]+>", "", abstract).strip()
            abstracts.append(clean_abstract)
            
        if journal:
            clean_journal = journal.strip()
            if clean_journal and len(clean_journal) > 2:
                journals[clean_journal] += 1
                
        # Tokenize text
        full_text = f"{clean_title} {abstract}".lower()
        words = re.findall(r"\b[a-záéíóúüñ0-9_\-]{3,}\b", full_text)
        filtered_words = [w for w in words if w not in STOPWORDS and not w.isdigit()]
        word_counter.update(filtered_words)
        
        # Bigrams
        for i in range(len(filtered_words) - 1):
            bg = f"{filtered_words[i]} {filtered_words[i+1]}"
            bigram_counter[bg] += 1
            
    conn.close()
    
    # Identify high-value scientific concept terms
    top_terms = [w for w, c in word_counter.most_common(150) if c >= 2]
    top_bigrams = [bg for bg, c in bigram_counter.most_common(100) if c >= 2]
    top_journals = [j for j, c in journals.most_common(30)]
    
    # Priority themes detected directly from the user's library
    curated_seeds = [
        "metagenomics", "metagenomica", "microbiome", "microbiota", "soil", "suelo",
        "16s", "its", "amplicon", "metabarcoding", "shotgun", "adn total", "illumina",
        "mags", "binning", "assembly", "nanopore", "long-reads", "mcra", "methanogen",
        "denitrification", "n2o", "verrucomicrobia", "rhizosphere", "dada2", "kraken",
        "deep learning", "foundation models", "bioinformatics", "pipeline"
    ]
    
    profile = {
        "source_db": zotero_path,
        "total_items": len(titles),
        "tags": tags,
        "top_journals": top_journals,
        "top_terms": top_terms,
        "top_bigrams": top_bigrams,
        "curated_seeds": curated_seeds,
        "sample_titles": titles[:15]
    }
    
    os.makedirs(os.path.dirname(PROFILE_OUTPUT), exist_ok=True)
    with open(PROFILE_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)
        
    print(f"✅ Zotero profile successfully created from {len(titles)} papers.")
    print(f"Top tags: {list(tags.keys())[:8]}")
    print(f"Top journals: {top_journals[:5]}")
    return profile


if __name__ == "__main__":
    extract_zotero_profile()
