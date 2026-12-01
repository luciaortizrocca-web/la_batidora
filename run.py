#!/usr/bin/env python3
"""
La Batidora - Metagenomics & Bioinformatics Paper Discovery System
CLI & Runner
"""

import os
import sys
import argparse

# Add repo to sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.data.database import init_db, get_stats
from src.engine.zotero_ingest import extract_zotero_profile
from src.engine.pipeline import run_pipeline
from src.exporter import export_static_site
from src.app.server import run_server


def main():
    parser = argparse.ArgumentParser(
        description="La Batidora: Paper discovery and curation for Metagenomics & Bioinformatics"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Command: server
    server_parser = subparsers.add_parser("server", help="Start the interactive local web dashboard")
    server_parser.add_argument("--port", type=int, default=8000, help="Port to run server on (default: 8000)")

    # Command: update
    update_parser = subparsers.add_parser("update", help="Fetch and score new papers from online sources")
    update_parser.add_argument("--offline", action="store_true", help="Run pipeline only on local/zotero data")

    # Command: zotero
    zotero_parser = subparsers.add_parser("zotero", help="Ingest and recalibrate preferences from local Zotero")
    zotero_parser.add_argument("--path", type=str, default=None, help="Custom path to zotero.sqlite")

    # Command: export
    export_parser = subparsers.add_parser("export", help="Export static web application to docs/ for GitHub Pages")

    # Command: stats
    stats_parser = subparsers.add_parser("stats", help="Show current radar statistics")

    # Command: tematico
    tem_parser = subparsers.add_parser("tematico", help="Búsqueda temática para armar la bibliografía de un paper")
    tem_parser.add_argument("--por-consulta", type=int, default=30, help="Resultados por consulta (default: 30)")
    tem_parser.add_argument("--desde", type=int, default=2022, help="Año mínimo de publicación (default: 2022)")
    tem_parser.add_argument("--referencias", type=str, default=None,
                            help="Ruta a un manuscrito .docx: importa su lista de referencias por DOI")
    tem_parser.add_argument("--etiqueta", type=str, default="short communication",
                            help="Nombre del manuscrito para el campo 'por qué te interesa'")

    args = parser.parse_args()

    if not args.command or args.command == "server":
        port = getattr(args, "port", 8000)
        # Ensure db exists
        init_db()
        run_server(port)

    elif args.command == "update":
        include_net = not args.offline
        res = run_pipeline(include_network=include_net, seed_zotero=True)
        export_static_site()

    elif args.command == "zotero":
        extract_zotero_profile(args.path)

    elif args.command == "export":
        export_static_site()

    elif args.command == "tematico":
        from src.engine.thematic_pipeline import run_thematic
        run_thematic(per_query=args.por_consulta, from_year=args.desde,
                     references_docx=args.referencias, references_label=args.etiqueta)
        export_static_site()

    elif args.command == "stats":
        init_db()
        stats = get_stats()
        print("\n--- La Batidora Stats ---")
        print(f"Total Papers : {stats['total']}")
        print(f"Inbox        : {stats['inbox']}")
        print(f"Tuiteados    : {stats['tweeted']}")
        print(f"Leídos       : {stats['read']}")
        print(f"Favoritos    : {stats['starred']}")
        print(f"Ocultos      : {stats['dismissed']}")
        print("\nCategorías activas:")
        for cat, cnt in stats["by_category"].items():
            print(f"  • {cat}: {cnt}")
        print("--------------------------\n")


if __name__ == "__main__":
    main()
