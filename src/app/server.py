"""
Lightweight REST & Web Server for Paper Radar.
Features: Papers API, APA Citations, Direct Zotero Cloud Sync (Consensus-style),
COinS for Zotero Connector, and RIS fallback.
"""

import os
import sys
import json
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.data.database import (
    get_papers, update_paper_status, get_stats, get_connection,
    get_setting, set_setting
)
from src.engine.classifier import get_all_categories
from src.engine.citation import format_apa, generate_ris, generate_bibtex, generate_coins
from src.engine.zotero_api import push_to_zotero
from src.engine.pipeline import run_pipeline


class RadarRequestHandler(BaseHTTPRequestHandler):
    def _send_json(self, data, status_code=200):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def _send_text(self, text, content_type="text/plain; charset=utf-8", status_code=200, filename=None):
        self.send_response(status_code)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(text.encode("utf-8"))

    def _send_html(self, html_path):
        if not os.path.exists(html_path):
            self.send_error(404, "File not found")
            return
        with open(html_path, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(content)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        # Index page (pre-rendered with initial papers & COinS tags for Zotero Connector)
        if path in ("/", "/index.html"):
            template_path = os.path.join(PROJECT_ROOT, "src", "app", "templates", "index.html")
            with open(template_path, "r", encoding="utf-8") as f:
                template_content = f.read()
            try:
                from src.app.renderer import render_initial_page
                papers_res = get_papers(status="inbox", page=1, page_size=15)
                rendered = render_initial_page(template_content, papers_res["papers"])
                self._send_text(rendered, content_type="text/html; charset=utf-8")
            except Exception as e:
                self._send_html(template_path)
            return

        # API: Categories
        if path == "/api/categories":
            self._send_json(get_all_categories())
            return

        # API: Stats
        if path == "/api/stats":
            self._send_json(get_stats())
            return

        # API: Zotero Config (get saved keys)
        if path == "/api/zotero/config":
            user_id = get_setting("zotero_user_id", "")
            has_key = bool(get_setting("zotero_api_key", ""))
            self._send_json({"user_id": user_id, "has_key": has_key})
            return

        # API: Citation (APA / BibTeX)
        if path.startswith("/api/papers/") and path.endswith("/citation"):
            parts = path.split("/")
            paper_id = urllib.parse.unquote(parts[3])
            fmt = query.get("format", ["apa"])[0].lower()
            
            with get_connection() as conn:
                row = conn.execute("SELECT * FROM papers WHERE id = ?", (paper_id,)).fetchone()
                if not row:
                    self._send_json({"error": "Paper not found"}, status_code=404)
                    return
                p = dict(row)
                if fmt == "bibtex":
                    res = {"format": "bibtex", "citation": generate_bibtex(p)}
                else:
                    res = {"format": "apa", "citation": format_apa(p)}
                self._send_json(res)
                return

        # API: Download RIS for manual import
        if path.startswith("/api/papers/") and path.endswith("/ris"):
            parts = path.split("/")
            paper_id = urllib.parse.unquote(parts[3])
            with get_connection() as conn:
                row = conn.execute("SELECT * FROM papers WHERE id = ?", (paper_id,)).fetchone()
                if not row:
                    self.send_error(404, "Paper not found")
                    return
                p = dict(row)
                ris_content = generate_ris(p)
                clean_name = "".join(c for c in p["title"][:25] if c.isalnum() or c in " _-").strip() or "paper"
                self._send_text(ris_content, content_type="application/x-research-info-systems", filename=f"{clean_name}.ris")
                return

        # API: Papers pagination
        if path == "/api/papers":
            status = query.get("status", ["inbox"])[0]
            category = query.get("category", ["all"])[0]
            search = query.get("search", [""])[0]
            page = int(query.get("page", [1])[0])
            page_size = int(query.get("page_size", [15])[0])

            res = get_papers(
                status=status,
                category=category,
                search=search,
                page=page,
                page_size=page_size
            )
            # Add APA citation and COinS OpenURL tags for Zotero Connector extension
            for p in res["papers"]:
                p["citation_apa"] = format_apa(p)
                p["coins"] = generate_coins(p)
                
            self._send_json(res)
            return

        self.send_error(404, "Endpoint not found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length) if content_length > 0 else b"{}"

        try:
            payload = json.loads(body.decode("utf-8")) if body else {}
        except Exception:
            payload = {}

        # API: Save Zotero credentials
        if path == "/api/zotero/config":
            user_id = payload.get("user_id", "").strip()
            api_key = payload.get("api_key", "").strip()
            if user_id:
                set_setting("zotero_user_id", user_id)
            if api_key:
                set_setting("zotero_api_key", api_key)
            self._send_json({"success": True, "user_id": user_id, "has_key": bool(api_key)})
            return

        # API: Direct Save to Zotero (Consensus style)
        if path == "/api/zotero/save":
            paper_id = payload.get("paper_id")
            if not paper_id:
                self._send_json({"error": "paper_id is required"}, status_code=400)
                return

            user_id = payload.get("user_id") or get_setting("zotero_user_id", "")
            api_key = payload.get("api_key") or get_setting("zotero_api_key", "")

            if not user_id or not api_key:
                self._send_json({
                    "needs_config": True,
                    "message": "Para guardar directamente en Zotero como en Consensus, conectá tu cuenta de Zotero con tu User ID y API Key."
                }, status_code=401)
                return

            with get_connection() as conn:
                row = conn.execute("SELECT * FROM papers WHERE id = ?", (paper_id,)).fetchone()
                if not row:
                    self._send_json({"error": "Paper not found"}, status_code=404)
                    return
                paper = dict(row)

            # Direct cloud sync to Zotero
            success, msg = push_to_zotero(paper, user_id, api_key)
            if success:
                # Mark as read/archived so it vanishes from Inbox
                update_paper_status(paper_id, "read")
                self._send_json({"success": True, "message": msg, "paper_id": paper_id})
            else:
                self._send_json({"success": False, "error": msg}, status_code=500)
            return

        # API: Update paper status
        if path.startswith("/api/papers/") and path.endswith("/status"):
            parts = path.split("/")
            paper_id = urllib.parse.unquote(parts[3])
            new_status = payload.get("status", "inbox")
            success = update_paper_status(paper_id, new_status)
            self._send_json({"success": success, "paper_id": paper_id, "new_status": new_status})
            return

        # API: Run pipeline update
        if path == "/api/update":
            try:
                result = run_pipeline(include_network=True, seed_zotero=False)
                self._send_json(result)
            except Exception as e:
                self._send_json({"error": str(e)}, status_code=500)
            return

        # API: Export static
        if path == "/api/export":
            try:
                from src.exporter import export_static_site
                out = export_static_site()
                self._send_json({"success": True, "output": out})
            except Exception as e:
                self._send_json({"error": str(e)}, status_code=500)
            return

        self.send_error(404, "Endpoint not found")


class RadarHTTPServer(HTTPServer):
    allow_reuse_address = True


def run_server(port: int = 8000):
    server_address = ("127.0.0.1", port)
    httpd = RadarHTTPServer(server_address, RadarRequestHandler)
    print(f"📡 MetaRadar local server running at http://localhost:{port}/")
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        httpd.server_close()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    run_server(port)
