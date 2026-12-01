"""
Static Site Exporter for GitHub Pages.
Generates an interactive standalone site in the `docs/` directory
with precomputed APA citations and client-side RIS generation.
"""

import os
import sys
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.data.database import get_papers, get_stats
from src.engine.classifier import get_all_categories
from src.engine.citation import format_apa

DOCS_DIR = os.path.join(PROJECT_ROOT, "docs")


def export_static_site() -> str:
    os.makedirs(DOCS_DIR, exist_ok=True)
    
    # 1. Export all papers with APA citations precomputed
    all_papers_res = get_papers(status="all", page=1, page_size=2000)
    for p in all_papers_res["papers"]:
        p["citation_apa"] = format_apa(p)
        
    categories = get_all_categories()
    stats = get_stats()
    
    data_payload = {
        "papers": all_papers_res["papers"],
        "categories": categories,
        "stats": stats
    }
    
    json_path = os.path.join(DOCS_DIR, "papers.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data_payload, f, indent=2, ensure_ascii=False)
        
    # 2. Copy/Adapt index.html for static GitHub Pages use
    template_path = os.path.join(PROJECT_ROOT, "src", "app", "templates", "index.html")
    with open(template_path, "r", encoding="utf-8") as f:
        html_content = f.read()
        
    try:
        from src.app.renderer import render_initial_page
        inbox_sample = [p for p in all_papers_res["papers"] if p.get("status") == "inbox"][:15]
        html_content = render_initial_page(html_content, inbox_sample)
    except Exception as e:
        pass
    static_override = """
    // --- GITHUB PAGES STATIC MODE OVERRIDES ---
    let staticData = null;

    async function initStaticMode() {
      try {
        const res = await fetch('papers.json');
        staticData = await res.json();
        categoriesCache = staticData.categories;
        renderCategoryFilters();
        
        const localOverrides = JSON.parse(localStorage.getItem('batidora_statuses') || localStorage.getItem('metaRadar_statuses') || '{}');
        staticData.papers.forEach(p => {
          if (localOverrides[p.id]) {
            p.status = localOverrides[p.id];
          }
        });
        
        recalculateStaticStats();
        loadPapers();
      } catch (err) {
        console.error("Failed loading static papers.json:", err);
      }
    }

    function recalculateStaticStats() {
      if (!staticData) return;
      const counts = { inbox: 0, read: 0, starred: 0, total: staticData.papers.length };
      staticData.papers.forEach(p => {
        if (counts[p.status] !== undefined) counts[p.status]++;
      });
      document.getElementById("badge-inbox").innerText = counts.inbox;
      document.getElementById("badge-read").innerText = counts.read;
      document.getElementById("badge-starred").innerText = counts.starred;
      document.getElementById("totalPapersCount").innerText = counts.total;
      document.getElementById("mobileInboxCount").innerText = counts.inbox;
    }

    const originalLoadPapers = loadPapers;
    loadPapers = async function() {
      if (!staticData) {
        return originalLoadPapers();
      }
      
      let filtered = staticData.papers.filter(p => {
        if (state.status !== 'all' && p.status !== state.status) return false;
        if (state.category !== 'all' && p.category !== state.category && !(p.secondary_categories || []).includes(state.category)) return false;
        if (state.search) {
          const tokens = state.search.toLowerCase().trim().split(/\\s+/).filter(Boolean);
          const haystack = [
            p.title || '',
            p.abstract || '',
            p.authors || '',
            p.journal || '',
            p.published_date || '',
            p.doi || '',
            p.why_relevant || ''
          ].join(' ').toLowerCase();
          if (!tokens.every(tok => haystack.includes(tok))) return false;
        }
        return true;
      });

      filtered.sort((a, b) => (b.score || 0) - (a.score || 0));

      const total = filtered.length;
      state.total = total;
      state.totalPages = Math.max(1, Math.ceil(total / state.pageSize));
      if (state.page > state.totalPages) state.page = 1;

      const start = (state.page - 1) * state.pageSize;
      const pageSlice = filtered.slice(start, start + state.pageSize);

      updatePaginationUI({
        page: state.page,
        page_size: state.pageSize,
        total: total,
        total_pages: state.totalPages
      });

      const list = document.getElementById("papersList");
      const emptyState = document.getElementById("emptyState");
      if (pageSlice.length === 0) {
        list.innerHTML = '';
        emptyState.classList.remove("hidden");
        emptyState.classList.add("flex");
      } else {
        emptyState.classList.add("hidden");
        emptyState.classList.remove("flex");
        renderPaperRows(pageSlice);
      }
      lucide.createIcons();
    };

    const originalChangeStatus = changePaperStatus;
    changePaperStatus = async function(paperId, newStatus) {
      if (staticData) {
        const p = staticData.papers.find(item => item.id === paperId);
        if (p) {
          p.status = newStatus;
          const overrides = JSON.parse(localStorage.getItem('batidora_statuses') || localStorage.getItem('metaRadar_statuses') || '{}');
          overrides[paperId] = newStatus;
          localStorage.setItem('batidora_statuses', JSON.stringify(overrides));
          showToast(`Guardado: ${newStatus}`);
          recalculateStaticStats();
          loadPapers();
          return;
        }
      }
      return originalChangeStatus(paperId, newStatus);
    };

    // Client-side RIS generator for Zotero in static mode
    const originalAddToZotero = addToZotero;
    addToZotero = function(paperId) {
      if (staticData) {
        const p = staticData.papers.find(item => item.id === paperId);
        if (p) {
          localStorage.setItem(`zotero_added_${paperId}`, 'true');
          const lines = [
            'TY  - JOUR',
            `TI  - ${p.title || ''}`,
            `JO  - ${p.journal || ''}`,
            `PY  - ${(p.published_date || '2026').slice(0, 4)}`,
            `DO  - ${p.doi || ''}`,
            `UR  - ${p.url || ''}`,
            `AB  - ${p.abstract || ''}`,
            `KW  - ${p.category || ''}`,
            `KW  - Metagenomics`
          ];
          if (p.authors) {
            p.authors.split(',').forEach(a => lines.push(`AU  - ${a.trim()}`));
          }
          lines.push('ER  - ');
          const blob = new Blob([lines.join('\\r\\n')], { type: 'application/x-research-info-systems' });
          const a = document.createElement('a');
          a.href = URL.createObjectURL(blob);
          const cleanName = (p.title || 'paper').slice(0, 25).replace(/[^a-zA-Z0-9]/g, '_');
          a.download = `${cleanName}.ris`;
          document.body.appendChild(a);
          a.click();
          showToast('Guardado en Zotero y archivado de Novedades');
          changePaperStatus(paperId, 'read');
          return;
        }
      }
      return originalAddToZotero(paperId);
    };

    if (window.location.protocol === 'file:' || !window.location.port || window.location.hostname.includes('github.io')) {
      document.addEventListener("DOMContentLoaded", () => {
        initStaticMode();
      });
    }
    """
    
    html_content = html_content.replace("</script>\n</body>", f"\n{static_override}\n</script>\n</body>")
    
    index_path = os.path.join(DOCS_DIR, "index.html")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"Static site successfully exported to {DOCS_DIR}")
    return DOCS_DIR


if __name__ == "__main__":
    export_static_site()
