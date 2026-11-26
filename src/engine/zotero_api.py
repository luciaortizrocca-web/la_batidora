"""
Direct Zotero Web API Integration (Consensus-style).
Pushes papers directly to user's Zotero account via api.zotero.org,
triggering automatic synchronization to Zotero Desktop.
"""

import requests
import re
from typing import Dict, Any, Tuple


def build_zotero_item(paper: Dict[str, Any]) -> Dict[str, Any]:
    """Converts a radar paper into a valid Zotero API item JSON."""
    item_type = "preprint" if "biorxiv" in paper.get("source", "") or "arxiv" in paper.get("source", "") else "journalArticle"
    
    # Parse authors
    raw_authors = paper.get("authors", "")
    creators = []
    if raw_authors:
        authors_list = [a.strip() for a in re.split(r"[,;]\s*", raw_authors) if a.strip()]
        for a in authors_list:
            if "," in a:
                parts = a.split(",", 1)
                creators.append({
                    "creatorType": "author",
                    "lastName": parts[0].strip(),
                    "firstName": parts[1].strip()
                })
            else:
                names = a.split()
                if len(names) == 1:
                    creators.append({"creatorType": "author", "name": names[0]})
                else:
                    creators.append({
                        "creatorType": "author",
                        "lastName": names[-1],
                        "firstName": " ".join(names[:-1])
                    })
                    
    year = ""
    pub_date = paper.get("published_date", "")
    if pub_date:
        ym = re.search(r"\b(19\d\d|20\d\d)\b", str(pub_date))
        if ym:
            year = ym.group(1)

    item = {
        "itemType": item_type,
        "title": paper.get("title", ""),
        "creators": creators,
        "abstractNote": paper.get("abstract", ""),
        "date": pub_date or year or "2026",
        "url": paper.get("url", ""),
        "DOI": paper.get("doi", "") or "",
        "tags": [
            {"tag": "La Batidora"},
            {"tag": paper.get("category", "Metagenomics")},
            {"tag": "Metagenomics"}
        ]
    }
    
    if item_type == "journalArticle":
        item["publicationTitle"] = paper.get("journal", "")
    else:
        item["repository"] = paper.get("journal", "Preprint Server")

    return item


def push_to_zotero(paper: Dict[str, Any], user_id: str, api_key: str) -> Tuple[bool, str]:
    """
    Directly posts item to user's Zotero library.
    URL: https://api.zotero.org/users/{userId}/items
    """
    if not user_id or not api_key:
        return False, "Faltan las credenciales de Zotero (User ID o API Key)."

    url = f"https://api.zotero.org/users/{user_id.strip()}/items"
    headers = {
        "Zotero-API-Key": api_key.strip(),
        "Content-Type": "application/json"
    }
    
    item_payload = [build_zotero_item(paper)]
    
    try:
        resp = requests.post(url, json=item_payload, headers=headers, timeout=12)
        if resp.status_code in (200, 201):
            return True, "Paper guardado con éxito en tu biblioteca de Zotero."
        elif resp.status_code == 403:
            return False, "Error 403: Tu API Key de Zotero no tiene permisos de escritura o es inválida."
        else:
            return False, f"Zotero API respondió con código {resp.status_code}: {resp.text[:100]}"
    except Exception as e:
        return False, f"Error al conectar con api.zotero.org: {e}"
