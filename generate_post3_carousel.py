import os
import shutil
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image

plt.style.use('default')
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Segoe UI', 'Arial', 'DejaVu Sans']

ASSETS_DIR = r'c:\Users\Mohammed Zain\Capstone Project\assets'
DESKTOP_DIR = r'C:\Users\Mohammed Zain\OneDrive\Desktop'
SEM3_DIR = r'd:\Germany\MSc Data Science\Sem 3'
ARTIFACT_DIR = r'C:\Users\Mohammed Zain\.gemini\antigravity\brain\5ade54c2-2762-462c-a9e8-a4ca2df3ae9e'

os.makedirs(ASSETS_DIR, exist_ok=True)

# 1080 x 1350 px at 200 DPI => 5.4 x 6.75 inches (4:5 mobile portrait)
FIG_W, FIG_H = 5.4, 6.75
DPI = 200
BG = '#090d16'
CARD = '#111827'


def add_pill(ax, x, y, w, h, text, bg, edge, fg, fs=8.5):
    p = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.02",
                               linewidth=1.1, edgecolor=edge, facecolor=bg, transform=ax.transAxes)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, fontsize=fs, weight='bold', color=fg,
            ha='center', va='center', transform=ax.transAxes)


def add_card(ax, x, y, w, h, edge='#1f2937', bg=CARD, lw=1.2):
    c = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.025",
                               linewidth=lw, edgecolor=edge, facecolor=bg, transform=ax.transAxes)
    ax.add_patch(c)


def new_slide(slide_num, total_slides=4):
    fig = plt.figure(figsize=(FIG_W, FIG_H), dpi=DPI, facecolor=BG)
    ax = fig.add_axes([0.06, 0.05, 0.88, 0.90], facecolor=BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    # Subtle top-right slide counter
    ax.text(0.99, 0.985, f"0{slide_num} / 0{total_slides}", fontsize=9, weight='bold',
            color='#64748b', ha='right', va='top', transform=ax.transAxes)
    return fig, ax


# ==============================================================================
# SLIDE 1: HERO HOOK
# ==============================================================================
def make_slide_1():
    fig, ax = new_slide(1)
    add_pill(ax, 0.01, 0.925, 0.58, 0.045, "AUTORECALL COPILOT  |  CASE STUDY", "#064e3b", "#10b981", "#6ee7b7", fs=8.5)

    ax.text(0.01, 0.86, "From 40% to 98% on\nAutomotive Safety AI", fontsize=22, weight='bold',
            color='#f8fafc', va='top', linespacing=1.15, transform=ax.transAxes)
    ax.text(0.01, 0.695, "Why pure vector search fails to count defects across\n1,006,636 NHTSA filings—and how SQL routing fixed it.",
            fontsize=10.5, color='#94a3b8', va='top', linespacing=1.35, transform=ax.transAxes)

    # Big Hero Stat Box
    add_card(ax, 0.01, 0.38, 0.98, 0.23, edge='#10b981', bg='#0d1f18', lw=1.6)
    ax.text(0.06, 0.57, "MIXED SAFETY QUERY ACCURACY (15Q)", fontsize=9, weight='bold',
            color='#6ee7b7', va='top', transform=ax.transAxes)
    ax.text(0.06, 0.51, "40.0%  ->  98.0%", fontsize=29, weight='bold',
            color='#34d399', va='top', transform=ax.transAxes)
    ax.text(0.06, 0.425, "+58.0 percentage points over Basic RAG  |  220 ms avg latency", fontsize=9.2,
            color='#cbd5e1', va='top', transform=ax.transAxes)

    # 3 Mini KPIs below
    minis = [
        (0.01, "1,006,636", "Official NHTSA\nComplaints", "#38bdf8"),
        (0.345, "96.7%", "Exact Count\nAccuracy (vs 0%)", "#fbbf24"),
        (0.68, "100%", "Verified Citation\nFaithfulness", "#34d399"),
    ]
    for mx, mval, mlbl, mc in minis:
        add_card(ax, mx, 0.14, 0.31, 0.19, edge='#1f2937', bg=CARD)
        ax.text(mx + 0.03, 0.295, mval, fontsize=14, weight='bold', color=mc, va='top', transform=ax.transAxes)
        ax.text(mx + 0.03, 0.225, mlbl, fontsize=8.8, color='#cbd5e1', va='top', linespacing=1.25, transform=ax.transAxes)

    add_pill(ax, 0.01, 0.02, 0.98, 0.065, "SWIPE TO SEE BENCHMARK, ARCHITECTURE & 3 REAL BUGS  ->",
             "#1e293b", "#334155", "#e2e8f0", fs=8.8)

    p = os.path.join(ASSETS_DIR, 'carousel_slide_1.png')
    plt.savefig(p, dpi=DPI, facecolor=BG)
    plt.close()
    return p


# ==============================================================================
# SLIDE 2: 3-WAY BENCHMARK CHART
# ==============================================================================
def make_slide_2():
    fig, ax = new_slide(2)
    add_pill(ax, 0.01, 0.925, 0.56, 0.045, "45-QUESTION VERIFIED BENCHMARK", "#1e1b4b", "#6366f1", "#c7d2fe", fs=8.5)

    ax.text(0.01, 0.86, "Plain LLM vs. Basic RAG\nvs. Agentic Router", fontsize=20, weight='bold',
            color='#f8fafc', va='top', linespacing=1.15, transform=ax.transAxes)
    ax.text(0.01, 0.72, "Basic RAG scored 0.0% on SQL count questions because\ntop-5 chunks hide true dataset totals.",
            fontsize=9.8, color='#94a3b8', va='top', linespacing=1.35, transform=ax.transAxes)

    # Embedded chart axes inside slide (ample room above bottom card)
    ax_ch = fig.add_axes([0.13, 0.22, 0.80, 0.41], facecolor=CARD)
    for sp in ax_ch.spines.values():
        sp.set_color('#374151')

    cats = ['Text\n(15Q)', 'SQL Count\n(15Q)', 'Mixed\n(15Q)', 'Motorcycles\n(18Q)', 'Overall\n(45Q)']
    p_vals = [55.0, 0.0, 25.0, 26.7, 26.7]
    b_vals = [85.0, 0.0, 40.0, 41.7, 41.7]
    a_vals = [95.0, 93.3, 98.0, 92.8, 95.4]

    x = np.arange(len(cats))
    w = 0.25
    r1 = ax_ch.bar(x - w, p_vals, w, label='Plain LLM', color='#f87171', edgecolor='#ef4444')
    r2 = ax_ch.bar(x, b_vals, w, label='Basic RAG (Top-5)', color='#38bdf8', edgecolor='#0284c7')
    r3 = ax_ch.bar(x + w, a_vals, w, label='Agentic RAG', color='#34d399', edgecolor='#059669')

    ax_ch.set_ylabel('Accuracy (%)', color='#f8fafc', fontsize=9, weight='bold')
    ax_ch.set_xticks(x)
    ax_ch.set_xticklabels(cats, color='#e2e8f0', fontsize=8)
    ax_ch.set_ylim(0, 118)
    ax_ch.grid(axis='y', color='#1f2937', linestyle='--', linewidth=0.8)
    ax_ch.tick_params(axis='y', colors='#94a3b8', labelsize=8)
    ax_ch.legend(facecolor='#0b0f19', edgecolor='#374151', labelcolor='#e2e8f0',
                 loc='upper center', bbox_to_anchor=(0.5, 1.01), ncol=3, fontsize=7.5)

    for bars, tc in [(r1, '#fca5a5'), (r2, '#7dd3fc'), (r3, '#6ee7b7')]:
        for rect in bars:
            h = rect.get_height()
            ax_ch.annotate(f'{h:.0f}%' if h in (0.0, 40.0, 55.0, 85.0, 95.0, 98.0) else f'{h:.1f}%',
                           xy=(rect.get_x() + rect.get_width() / 2, h),
                           xytext=(0, 2), textcoords="offset points",
                           ha='center', va='bottom', color=tc, fontsize=6.8, weight='bold')

    # Bottom takeaway strip
    add_card(ax, 0.01, 0.02, 0.98, 0.10, edge='#38bdf8', bg='#082032')
    ax.text(0.04, 0.088, "SPEED BONUS: 220.1 ms Agentic vs. 252.3 ms Basic RAG",
            fontsize=9.2, weight='bold', color='#38bdf8', va='top', transform=ax.transAxes)
    ax.text(0.04, 0.052, "Pure count queries skip vector embedding and execute directly in DuckDB.",
            fontsize=8.3, color='#cbd5e1', va='top', transform=ax.transAxes)

    p = os.path.join(ASSETS_DIR, 'carousel_slide_2.png')
    plt.savefig(p, dpi=DPI, facecolor=BG)
    plt.close()
    return p


# ==============================================================================
# SLIDE 3: HOW THE HYBRID ARCHITECTURE WORKS
# ==============================================================================
def make_slide_3():
    fig, ax = new_slide(3)
    add_pill(ax, 0.01, 0.925, 0.50, 0.045, "SYSTEM ARCHITECTURE", "#083344", "#06b6d4", "#a5f3fc", fs=8.5)

    ax.text(0.01, 0.87, "How the Agentic Router\nHandles Mixed Queries", fontsize=20, weight='bold',
            color='#f8fafc', va='top', linespacing=1.15, transform=ax.transAxes)
    ax.text(0.01, 0.74, "Separating structured SQL counts from unstructured\nsymptom search stops hallucinations and motorcycle dilution.",
            fontsize=9.5, color='#94a3b8', va='top', linespacing=1.35, transform=ax.transAxes)

    boxes = [
        (0.51, 0.122, "#6366f1", "#c7d2fe", "1. Intent Router + Entity Parser",
         "Classifies query as SQL, Text, or Hybrid. Extracts make, model series,\nyears, and vehicle domain gate (motorcycle vs. passenger_car)."),
        (0.35, 0.125, "#38bdf8", "#7dd3fc", "2A. DuckDB SQL Engine (1,006,636 rows)",
         "Executes exact COUNT(*), crash stats, and 209,408 recall campaign\nlookups in milliseconds—never capped at top-5 chunks."),
        (0.19, 0.125, "#a855f7", "#d8b4fe", "2B. Domain-Gated ChromaDB (10,960 vectors)",
         "Filters by vehicle_category so 1M car complaints never bury 5,560\nmotorcycle safety signals (100% Retrieval Hit@5)."),
        (0.025, 0.130, "#10b981", "#6ee7b7", "3. Mandatory ID Audit Before Reply",
         "Verifies every cited CMPLID & CAMPNO against DuckDB prior to output.\nResult: 100.0% citation faithfulness across all 45 queries."),
    ]
    for by, bh, edge, tc, title, body in boxes:
        add_card(ax, 0.01, by, 0.98, bh, edge=edge, bg=CARD, lw=1.3)
        ax.text(0.045, by + bh - 0.022, title, fontsize=10.5, weight='bold', color=tc, va='top', transform=ax.transAxes)
        ax.text(0.045, by + bh - 0.058, body, fontsize=8.4, color='#cbd5e1', va='top', linespacing=1.35, transform=ax.transAxes)

    p = os.path.join(ASSETS_DIR, 'carousel_slide_3.png')
    plt.savefig(p, dpi=DPI, facecolor=BG)
    plt.close()
    return p


# ==============================================================================
# SLIDE 4: 3 REAL BUGS CAUGHT + CTA
# ==============================================================================
def make_slide_4():
    fig, ax = new_slide(4)
    add_pill(ax, 0.01, 0.925, 0.58, 0.045, "HONEST ERROR ANALYSIS", "#451a03", "#f59e0b", "#fde68a", fs=8.5)

    ax.text(0.01, 0.87, "3 Real Bugs Our Benchmark\nCaught Before Shipping", fontsize=20, weight='bold',
            color='#f8fafc', va='top', linespacing=1.15, transform=ax.transAxes)
    ax.text(0.01, 0.74, "Automated evaluation on real federal tables didn't just give a\n95.4% score—it exposed exact failure points to fix next.",
            fontsize=9.5, color='#94a3b8', va='top', linespacing=1.35, transform=ax.transAxes)

    bugs = [
        (0.49, 0.145, "#ef4444", "#fca5a5", "Bug 1: Silent Filter Typo Left 0 Cars in ChromaDB",
         "My indexing script filtered on 'car' while DuckDB stored 'passenger_car'.\nChecking counts per category caught it before evaluation—fixed & rebuilt\nto 10,960 real narratives (5,560 bikes + 5,400 cars)."),
        (0.305, 0.145, "#f59e0b", "#fde68a", "Bug 2: Dropped Recall Count on Compound Queries",
         "When asked for BOTH KTM complaints and recalls, SQL computed 285 and 18,\nbut the answer formatter missed the phrasing and omitted the 18.\nCaught directly in evaluation logs (0.0% on that test item)."),
        (0.12, 0.145, "#38bdf8", "#7dd3fc", "Bug 3: Newest-First Sorting Hiding Landmark Recalls",
         "Sorting recalls strictly by ORDER BY CAMPNO DESC LIMIT 8 filled the prompt\nwith 2024-2025 filings on Ford F-150 & Hyundai, hiding iconic earlier\ncampaigns (like 20V332000 & 15V568000)."),
    ]
    for by, bh, edge, tc, title, body in bugs:
        add_card(ax, 0.01, by, 0.98, bh, edge=edge, bg=CARD, lw=1.2)
        ax.text(0.045, by + bh - 0.022, title, fontsize=10, weight='bold', color=tc, va='top', transform=ax.transAxes)
        ax.text(0.045, by + bh - 0.056, body, fontsize=8.3, color='#cbd5e1', va='top', linespacing=1.32, transform=ax.transAxes)

    add_pill(ax, 0.01, 0.02, 0.98, 0.072, "FULL CODE, STREAMLIT APP & 45Q BENCHMARK IN COMMENTS  ->",
             "#064e3b", "#10b981", "#6ee7b7", fs=8.8)

    p = os.path.join(ASSETS_DIR, 'carousel_slide_4.png')
    plt.savefig(p, dpi=DPI, facecolor=BG)
    plt.close()
    return p


def build_pdf_carousel(slide_paths, out_pdf):
    images = [Image.open(p).convert("RGB") for p in slide_paths]
    images[0].save(out_pdf, save_all=True, append_images=images[1:])
    print(f"Built 4-slide PDF carousel: {out_pdf}")


if __name__ == "__main__":
    slides = [make_slide_1(), make_slide_2(), make_slide_3(), make_slide_4()]
    pdf_path = os.path.join(ASSETS_DIR, 'LinkedIn_Post_3_Carousel.pdf')
    build_pdf_carousel(slides, pdf_path)

    # Sync PDF carousel + individual slides to Desktop, Sem 3, and Artifacts
    shutil.copy2(pdf_path, os.path.join(DESKTOP_DIR, 'LinkedIn_Post_3_Carousel.pdf'))
    shutil.copy2(pdf_path, os.path.join(SEM3_DIR, 'LinkedIn_Post_3_Carousel.pdf'))
    for i, sp in enumerate(slides, 1):
        shutil.copy2(sp, os.path.join(ARTIFACT_DIR, f'carousel_slide_{i}.png'))
        shutil.copy2(sp, os.path.join(DESKTOP_DIR, f'LinkedIn_Post_3_Slide_{i}.png'))
    print("Synced LinkedIn_Post_3_Carousel.pdf and all 4 slides to Desktop, Sem 3, and Artifacts!")
