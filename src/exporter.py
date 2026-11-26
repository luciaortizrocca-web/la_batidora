"""
Static Site Exporter for GitHub Pages.
Generates an interactive standalone site in the `docs/` directory
with all data compiled into JSON and embedded client-side logic.
"""

import os
import sys
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.data.database import get_papers, get_stats
from src.engine.classifier import get_all_categories

DOCS_DIR = os.path.join(PROJECT_ROOT, "docs")


def export_static_site() -> str:
    os.makedirs(DOCS_DIR, exist_ok=True)
    
    # 1. Export all papers
    all_papers_res = get_papers(status="all", page=1, page_size=1000)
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
        
    # Inject static data handler replacement into the HTML script
    static_override = """
    // --- GITHUB PAGES STATIC MODE OVERRIDES ---
    let staticData = null;

    async function initStaticMode() {
      try {
        const res = await fetch('papers.json');
        staticData = await res.json();
        categoriesCache = staticData.categories;
        renderCategoryFilters();
        
        // Restore local statuses if user has marked them in browser
        const localOverrides = JSON.parse(localStorage.getItem('metaRadar_statuses') || '{}');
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
      const counts = { inbox: 0, tweeted: 0, read: 0, starred: 0, total: staticData.papers.length };
      staticData.papers.forEach(p => {
        if (counts[p.status] !== undefined) counts[p.status]++;
      });
      document.getElementById("badge-inbox").innerText = counts.inbox;
      document.getElementById("badge-tweeted").innerText = counts.tweeted;
      document.getElementById("badge-read").innerText = counts.read;
      document.getElementById("badge-starred").innerText = counts.starred;
      document.getElementById("totalPapersCount").innerText = counts.total;
      document.getElementById("mobileInboxCount").innerText = counts.inbox;
    }

    // Override loadPapers to work completely client-side in static mode
    const originalLoadPapers = loadPapers;
    loadPapers = async function() {
      if (!staticData) {
        return originalLoadPapers();
      }
      
      let filtered = staticData.papers.filter(p => {
        if (state.status !== 'all' && p.status !== state.status) return false;
        if (state.category !== 'all' && p.category !== state.category && !(p.secondary_categories || []).includes(state.category)) return false;
        if (state.search) {
          const s = state.search.toLowerCase();
          const match = (p.title || '').toLowerCase().includes(s) || 
                        (p.abstract || '').toLowerCase().includes(s) || 
                        (p.authors || '').toLowerCase().includes(s);
          if (!match) return false;
        }
        return true;
      });

      // Sort by score descending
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

      const grid = document.getElementById("papersGrid");
      const emptyState = document.getElementById("emptyState");
      if (pageSlice.length === 0) {
        grid.innerHTML = '';
        emptyState.classList.remove("hidden");
        emptyState.classList.add("flex");
      } else {
        emptyState.classList.add("hidden");
        emptyState.classList.remove("flex");
        renderPaperCards(pageSlice);
      }
      lucide.createIcons();
    };

    // Override changePaperStatus to save to localStorage
    const originalChangeStatus = changePaperStatus;
    changePaperStatus = async function(paperId, newStatus) {
      if (staticData) {
        const p = staticData.papers.find(item => item.id === paperId);
        if (p) {
          p.status = newStatus;
          const overrides = JSON.parse(localStorage.getItem('metaRadar_statuses') || '{}');
          overrides[paperId] = newStatus;
          localStorage.setItem('metaRadar_statuses', JSON.stringify(overrides));
          showToast(`Guardado localmente: ${newStatus}`);
          recalculateStaticStats();
          loadPapers();
          return;
        }
      }
      return originalChangeStatus(paperId, newStatus);
    };

    // If running from file:// or GitHub Pages without backend server, switch to static mode
    if (window.location.protocol === 'file:' || !window.location.port || window.location.hostname.includes('github.io')) {
      document.addEventListener("DOMContentLoaded", () => {
        initStaticMode();
      });
    }
    """
    
    # Inject before </script></body>
    html_content = html_content.replace("</script>\n</body>", f"\n{static_override}\n</script>\n</body>")
    
    index_path = os.path.join(DOCS_DIR, "index.html")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"📦 Static site successfully exported to {DOCS_DIR}")
    return DOCS_DIR


if __name__ == "__main__":
    export_static_site()
