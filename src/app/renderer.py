"""
Server-side HTML renderer.
Pre-renders initial papers and OpenURL COinS tags into index.html
so Zotero Connector extension detects the papers immediately on page load.
"""

import html
from typing import List, Dict, Any
from src.engine.classifier import get_all_categories
from src.engine.citation import format_apa, generate_coins


def render_paper_row_html(paper: Dict[str, Any], categories: List[Dict[str, Any]]) -> str:
    cat = next((c for c in categories if c["id"] == paper.get("category")), {
        "name": paper.get("category", "Metagenómica"),
        "badge_bg": "bg-slate-800 text-slate-300 border-slate-700",
        "dot_color": "#10b981"
    })
    
    coins = generate_coins(paper)
    coins_escaped = html.escape(coins, quote=True)
    title_escaped = html.escape(paper.get("title", ""))
    journal_escaped = html.escape(paper.get("journal", "Journal"))
    authors_escaped = html.escape(paper.get("authors", ""))
    why_escaped = html.escape(paper.get("why_relevant", ""))
    url = paper.get("url", "#")
    doi = paper.get("doi", "")
    pid = paper.get("id", "")
    score = paper.get("score", 0.0)
    date = paper.get("published_date", "2026")

    doi_button = ""
    if doi:
        doi_button = f"""
        <button 
          onclick="copyDoi('{html.escape(doi, quote=True)}')" 
          title="Copiar DOI para la varita mágica 🪄 de Zotero"
          class="flex items-center gap-1 px-2 py-1 rounded-lg text-[11px] font-mono font-semibold bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 transition-all cursor-pointer"
        >
          <i data-lucide="copy" class="w-3 h-3 text-emerald-400"></i>
          <span>DOI</span>
        </button>
        """

    return f"""
    <div class="bg-slate-900/70 border border-slate-800/90 hover:border-slate-700 rounded-xl p-3.5 flex flex-col gap-2 transition-all hover:bg-slate-900 group">
      <!-- Embedded OpenURL COinS Tag for Zotero Connector extension -->
      <span class="Z3988" title="{coins_escaped}"></span>

      <!-- Row Top Line: Badges & Actions -->
      <div class="flex items-center justify-between gap-3 flex-wrap sm:flex-nowrap">
        <div class="flex items-center gap-2 flex-wrap text-xs">
          <span class="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-lg text-[11px] font-semibold border {cat['badge_bg']}">
            <span class="w-1.5 h-1.5 rounded-full" style="background-color: {cat['dot_color']}"></span>
            {cat['name']}
          </span>

          <span class="text-slate-300 font-semibold text-[11px]">{journal_escaped}</span>
          <span class="text-slate-500 text-[11px]">•</span>
          <span class="text-slate-400 text-[11px]">{date}</span>
          <span class="px-1.5 py-0.2 rounded text-[10px] font-mono font-bold bg-slate-800 text-slate-400 border border-slate-700">★ {score}</span>
        </div>

        <!-- Action buttons toolbar -->
        <div class="flex items-center gap-1">
          {doi_button}

          <a 
            href="{url}" 
            target="_blank" 
            rel="noopener noreferrer"
            title="Abrir publicación original (bioRxiv, PubMed, Journal)"
            class="flex items-center gap-1 px-2 py-1 rounded-lg text-[11px] font-semibold bg-slate-800 hover:bg-sky-950/40 hover:text-sky-300 text-slate-300 border border-slate-700 transition-all cursor-pointer"
          >
            <i data-lucide="external-link" class="w-3 h-3 text-sky-400"></i>
            <span>Abrir</span>
          </a>

          <button 
            onclick="openCiteModalById('{html.escape(pid, quote=True)}')" 
            title="Ver cita en formato APA"
            class="flex items-center gap-1 px-2 py-1 rounded-lg text-[11px] font-semibold bg-slate-800 hover:bg-emerald-950/40 hover:text-emerald-400 text-slate-300 border border-slate-700 transition-all cursor-pointer"
          >
            <i data-lucide="quote" class="w-3 h-3 text-emerald-400"></i>
            <span>Citar (APA)</span>
          </button>

          <button 
            onclick="markSavedToZotero('{html.escape(pid, quote=True)}')" 
            title="Marcar como guardado en Zotero (archivar de novedades)"
            class="flex items-center gap-1 px-2 py-1 rounded-lg text-[11px] font-semibold bg-slate-800 hover:bg-red-950/40 hover:text-red-400 text-slate-300 border border-slate-700 transition-all cursor-pointer"
          >
            <i data-lucide="bookmark-check" class="w-3 h-3 text-red-400"></i>
            <span>Guardado</span>
          </button>

          <button 
            onclick="changePaperStatus('{html.escape(pid, quote=True)}', 'dismissed')" 
            title="No me interesa (ocultar)"
            class="p-1 rounded-lg text-slate-500 hover:text-rose-400 transition-colors cursor-pointer"
          >
            <i data-lucide="eye-off" class="w-4 h-4"></i>
          </button>
        </div>
      </div>

      <!-- Title & Authors -->
      <div>
        <h3 class="font-bold text-sm text-slate-100 group-hover:text-emerald-300 transition-colors leading-snug">
          <a href="{url}" target="_blank" rel="noopener noreferrer" class="hover:underline flex items-center gap-1.5">
            <span>{title_escaped}</span>
            <i data-lucide="arrow-up-right" class="w-3.5 h-3.5 opacity-60 flex-shrink-0"></i>
          </a>
        </h3>
        <p class="text-[11px] text-slate-400 mt-0.5 truncate">{authors_escaped}</p>
      </div>

      <!-- Highlight -->
      <div class="flex items-center gap-2 text-xs text-emerald-300/90 bg-emerald-950/20 border border-emerald-500/20 px-2.5 py-1 rounded-lg">
        <i data-lucide="lightbulb" class="w-3.5 h-3.5 text-emerald-400 flex-shrink-0"></i>
        <span class="font-medium">{why_escaped}</span>
      </div>
    </div>
    """


def render_initial_page(template_html: str, papers: List[Dict[str, Any]]) -> str:
    categories = get_all_categories()
    
    # Render rows
    rows_html = "\n".join([render_paper_row_html(p, categories) for p in papers])
    
    # Inject into template
    target_div = '<div id="papersList" class="flex flex-col gap-2.5">'
    replacement = f'{target_div}\n{rows_html}'
    
    if target_div in template_html:
        # Replace the skeleton with the real pre-rendered rows
        parts = template_html.split(target_div, 1)
        # Find end of skeleton div
        rest = parts[1]
        skeleton_end = rest.find('</div>\n    </div>')
        if skeleton_end != -1:
            rest_clean = rest[skeleton_end + len('</div>\n    </div>'):]
            return f"{parts[0]}{target_div}\n{rows_html}\n    </div>{rest_clean}"
            
    return template_html
