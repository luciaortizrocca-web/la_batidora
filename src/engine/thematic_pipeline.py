"""
Orquestador del modo "búsqueda temática".
Inserta papers en la misma base (radar.sqlite) como 'inbox', sin tocar
los que ya existen ni el estado de los que ya curaste.
"""

import os
import sys
from typing import Dict, Any, Optional

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.data.database import init_db, upsert_paper, get_connection
from src.fetchers.thematic_fetcher import fetch_thematic_papers, fetch_reference_papers


def _existing_dois() -> set:
    with get_connection() as conn:
        rows = conn.execute("SELECT doi FROM papers WHERE doi IS NOT NULL AND doi != ''").fetchall()
    return {r["doi"].lower() for r in rows}


def run_thematic(per_query: int = 30, from_year: int = 2022,
                 references_docx: Optional[str] = None,
                 references_label: str = "short communication") -> Dict[str, Any]:
    init_db()
    known = _existing_dois()
    counts: Dict[str, int] = {}
    skipped = 0
    missing = []

    batches = []
    if references_docx:
        print(f"[1/2] Importando referencias de: {references_docx}")
        refs, missing = fetch_reference_papers(references_docx, references_label)
        print(f"   Encontradas: {len(refs)} | No encontradas: {len(missing)}")
        batches.append(refs)

    print(f"[2/2] Búsquedas temáticas en OpenAlex (desde {from_year}, {per_query} por consulta)...")
    batches.append(fetch_thematic_papers(per_query=per_query, from_year=from_year))

    for batch in batches:
        for p in batch:
            if p["doi"] and p["doi"] in known:
                skipped += 1  # ya está en la base (por cualquier fuente): no se duplica
                continue
            if upsert_paper(p):
                counts[p["category"]] = counts.get(p["category"], 0) + 1
                if p["doi"]:
                    known.add(p["doi"])
            else:
                skipped += 1

    print("\n--- Resultado de la búsqueda temática ---")
    for cat, n in sorted(counts.items()):
        print(f"  {cat:16s}: {n} nuevos")
    print(f"  Ya existentes (no duplicados): {skipped}")
    if missing:
        print(f"\n  Referencias no encontradas en OpenAlex ({len(missing)}):")
        for m in missing:
            print(f"   - {m[:110]}")
    return {"new_by_category": counts, "skipped": skipped, "missing_references": missing}
