"""
Scoring & Feedback Learning Engine.
Ranks papers according to user interests (from Zotero) and continuously adapts
based on actions taken (Read, Tweeted, Dismissed).
"""

import json
import os
import re
import math
from datetime import datetime
from typing import Dict, Any, List, Tuple

PROFILE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "zotero_profile.json")

# High-impact bioinformatics & microbiology journals
TOP_JOURNALS_BOOST = {
    "nature methods": 1.4,
    "nature biotechnology": 1.4,
    "nature communications": 1.3,
    "genome biology": 1.35,
    "microbiome": 1.4,
    "the isme journal": 1.35,
    "isme j": 1.35,
    "bioinformatics": 1.3,
    "nucleic acids research": 1.25,
    "gigascience": 1.2,
    "biorxiv": 1.15,
    "applied and environmental microbiology": 1.25,
    "frontiers in microbiology": 1.1
}


class PaperScorer:
    def __init__(self, profile_path: str = PROFILE_PATH, db_path: str = None):
        self.profile = self._load_profile(profile_path)
        self.db_path = db_path
        
    def _load_profile(self, path: str) -> Dict[str, Any]:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "tags": {},
            "top_terms": [],
            "top_bigrams": [],
            "curated_seeds": []
        }
        
    def score_paper(self, paper: Dict[str, Any], feedback_weights: Dict[str, float] = None) -> float:
        """
        Computes relevance score (0.0 - 100.0) for a given paper.
        """
        title = paper.get("title", "").lower()
        abstract = paper.get("abstract", "").lower()
        journal = paper.get("journal", "").lower()
        category = paper.get("category", "environmental_soil")
        published_date = paper.get("published_date", "")
        
        full_text = f"{title} {abstract}"
        base_score = 10.0
        
        # 1. Zotero Term Matches
        zotero_terms = self.profile.get("top_terms", [])[:100]
        term_matches = 0
        for term in zotero_terms:
            if re.search(r"\b" + re.escape(term) + r"\b", full_text):
                # Extra points for title match
                if re.search(r"\b" + re.escape(term) + r"\b", title):
                    term_matches += 3
                else:
                    term_matches += 1
        base_score += min(35.0, term_matches * 1.5)
        
        # 2. Bigrams match
        zotero_bigrams = self.profile.get("top_bigrams", [])[:50]
        for bg in zotero_bigrams:
            if bg in full_text:
                base_score += 4.0 if bg in title else 2.0
                
        # 3. High-priority seeds
        seeds = self.profile.get("curated_seeds", [])
        for seed in seeds:
            if re.search(r"\b" + re.escape(seed) + r"\b", full_text):
                base_score += 3.0 if seed in title else 1.0
                
        # 4. Journal Boost
        for j_name, boost in TOP_JOURNALS_BOOST.items():
            if j_name in journal:
                base_score *= boost
                break
                
        # 5. Feedback learning modifiers
        if feedback_weights:
            cat_modifier = feedback_weights.get(f"cat_{category}", 1.0)
            base_score *= cat_modifier
            
        # 6. Recency Boost (within last 30 days)
        if published_date:
            try:
                pub_dt = datetime.strptime(published_date[:10], "%Y-%m-%d")
                days_old = (datetime.utcnow() - pub_dt).days
                if days_old <= 7:
                    base_score *= 1.25
                elif days_old <= 30:
                    base_score *= 1.10
                elif days_old > 180:
                    base_score *= 0.85
            except Exception:
                pass
                
        return round(min(100.0, max(1.0, base_score)), 1)


def compute_feedback_weights(conn) -> Dict[str, float]:
    """
    Analyzes user actions in feedback_log to calculate category preference multipliers.
    Tweeted / Read = positive boost
    Dismissed = negative damper
    """
    weights = {}
    try:
        rows = conn.execute("""
            SELECT category, new_status, COUNT(*) as cnt
            FROM feedback_log
            GROUP BY category, new_status
        """).fetchall()
        
        stats = {}
        for row in rows:
            cat = row["category"]
            status = row["new_status"]
            cnt = row["cnt"]
            if cat not in stats:
                stats[cat] = {"tweeted": 0, "read": 0, "dismissed": 0, "starred": 0}
            stats[cat][status] = stats[cat].get(status, 0) + cnt
            
        for cat, counts in stats.items():
            pos = (counts.get("tweeted", 0) * 3) + (counts.get("starred", 0) * 2) + counts.get("read", 0)
            neg = counts.get("dismissed", 0)
            
            # Multiplier between 0.5 and 1.8
            if pos + neg > 0:
                balance = (pos - neg) / (pos + neg + 2.0)
                multiplier = 1.0 + (balance * 0.5)
                weights[f"cat_{cat}"] = max(0.5, min(1.8, multiplier))
    except Exception:
        pass
        
    return weights
