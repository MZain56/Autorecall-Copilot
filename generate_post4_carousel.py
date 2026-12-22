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
    ax.text(0.99, 0.985, f"0{slide_num} / 0{total_slides}", fontsize=9, weight='bold',
            color='#64748b', ha='right', va='top', transform=ax.transAxes)
    return fig, ax


# ==============================================================================
# SLIDE 1: FEATURE FREEZE HERO
# ==============================================================================
def make_slide_1():
    fig, ax = new_slide(1)
    add_pill(ax, 0.01, 0.925, 0.62, 0.045, "AUTORECALL COPILOT  |  RELEASE v1.0", "#064e3b", "#10b981", "#6ee7b7", fs=8.3)

    ax.text(0.01, 0.86, "95.4% to 98.3%:\n100% SQL & Mixed Accuracy", fontsize=20.5, weight='bold',
            color='#f8fafc', va='top', linespacing=1.18, transform=ax.transAxes)
    ax.text(0.01, 0.695, "Fixing 3 real evaluation bugs boosted mixed safety query\naccuracy from 40% (Basic RAG) to 100.0% across 1M+ records.",
            fontsize=10.0, color='#94a3b8', va='top', linespacing=1.35, transform=ax.transAxes)

    # Hero Card
    add_card(ax, 0.01, 0.38, 0.98, 0.23, edge='#10b981', bg='#0d1f18', lw=1.6)
    ax.text(0.06, 0.57, "MIXED & SQL BENCHMARK ACCURACY (30Q)", fontsize=9, weight='bold',
            color='#6ee7b7', va='top', transform=ax.transAxes)
    ax.text(0.06, 0.505, "40.0% to 100.0%", fontsize=27, weight='bold',
            color='#34d399', va='top', transform=ax.transAxes)
    ax.text(0.06, 0.422, "+60.0 percentage points over Basic RAG  |  232.7 ms avg latency", fontsize=9.0,
            color='#cbd5e1', va='top', transform=ax.transAxes)

    # 3 Mini KPIs below
    minis = [
        (0.01, "98.3%", "Overall Score\n(45 Questions)", "#38bdf8"),
        (0.345, "100%", "Exact Counts\n(30/30 Queries)", "#fbbf24"),
        (0.68, "8 / 8", "Pytest Checks\nPassing Cleanly", "#34d399"),
    ]
    for mx, mval, mlbl, mc in minis:
        add_card(ax, mx, 0.14, 0.31, 0.19, edge='#1f2937', bg=CARD)
        ax.text(mx + 0.03, 0.295, mval, fontsize=15, weight='bold', color=mc, va='top', transform=ax.transAxes)
        ax.text(mx + 0.03, 0.222, mlbl, fontsize=8.8, color='#cbd5e1', va='top', linespacing=1.25, transform=ax.transAxes)

    add_pill(ax, 0.01, 0.02, 0.98, 0.065, "SWIPE FOR ROOT-CAUSE FIXES, BENCHMARK & GUARDRAILS",
             "#1e293b", "#334155", "#e2e8f0", fs=8.5)

    p = os.path.join(ASSETS_DIR, 'post4_slide_1.png')
    plt.savefig(p, dpi=DPI, facecolor=BG)
    plt.close()
    return p


# ==============================================================================
# SLIDE 2: FINAL 3-WAY BENCHMARK CHART
# ==============================================================================
def make_slide_2():
    fig, ax = new_slide(2)
    add_pill(ax, 0.01, 0.925, 0.62, 0.045, "FINAL 45-QUESTION EVALUATION", "#1e1b4b", "#6366f1", "#c7d2fe", fs=8.5)

    ax.text(0.01, 0.86, "Plain LLM vs. Basic RAG\nvs. Agentic RAG v1.0", fontsize=20, weight='bold',
            color='#f8fafc', va='top', linespacing=1.15, transform=ax.transAxes)
    ax.text(0.01, 0.72, "Zero SQL or mixed failures remain across 1,006,636 NHTSA\ncomplaints and 209,408 recall filings.",
            fontsize=9.6, color='#94a3b8', va='top', linespacing=1.35, transform=ax.transAxes)

    ax_ch = fig.add_axes([0.13, 0.22, 0.80, 0.41], facecolor=CARD)
    for sp in ax_ch.spines.values():
        sp.set_color('#374151')

    cats = ['Text\n(15Q)', 'SQL Count\n(15Q)', 'Mixed\n(15Q)', 'Motorcycles\n(18Q)', 'Overall\n(45Q)']
    p_vals = [55.0, 0.0, 25.0, 26.7, 26.7]
    b_vals = [85.0, 0.0, 40.0, 41.7, 41.7]
    a_vals = [95.0, 100.0, 100.0, 98.3, 98.3]

    x = np.arange(len(cats))
    w = 0.25
    r1 = ax_ch.bar(x - w, p_vals, w, label='Plain LLM', color='#f87171', edgecolor='#ef4444')
    r2 = ax_ch.bar(x, b_vals, w, label='Basic RAG (Top-5)', color='#38bdf8', edgecolor='#0284c7')
    r3 = ax_ch.bar(x + w, a_vals, w, label='Agentic RAG v1.0', color='#34d399', edgecolor='#059669')

    ax_ch.set_ylabel('Accuracy (%)', color='#f8fafc', fontsize=9, weight='bold')
    ax_ch.set_xticks(x)
    ax_ch.set_xticklabels(cats, color='#e2e8f0', fontsize=8)
    ax_ch.set_ylim(0, 120)
    ax_ch.grid(axis='y', color='#1f2937', linestyle='--', linewidth=0.8)
    ax_ch.tick_params(axis='y', colors='#94a3b8', labelsize=8)
    ax_ch.legend(facecolor='#0b0f19', edgecolor='#374151', labelcolor='#e2e8f0',
                 loc='upper center', bbox_to_anchor=(0.5, 1.01), ncol=3, fontsize=7.4)

    for bars, tc in [(r1, '#fca5a5'), (r2, '#7dd3fc'), (r3, '#6ee7b7')]:
        for rect in bars:
            h = rect.get_height()
            lbl = f'{h:.0f}%' if h in (0.0, 25.0, 40.0, 55.0, 85.0, 95.0, 100.0) else f'{h:.1f}%'
            ax_ch.annotate(lbl,
                           xy=(rect.get_x() + rect.get_width() / 2, h),
                           xytext=(0, 2), textcoords="offset points",
                           ha='center', va='bottom', color=tc, fontsize=6.8, weight='bold')

    add_card(ax, 0.01, 0.02, 0.98, 0.105, edge='#38bdf8', bg='#082032')
    ax.text(0.04, 0.092, "FASTER THAN BASIC RAG: 232.7 ms vs. 260.3 ms",
            fontsize=9.2, weight='bold', color='#38bdf8', va='top', transform=ax.transAxes)
    ax.text(0.04, 0.055, "100.0% Hit@5 and 100.0% CMPLID/CAMPNO verification faithfulness.",
            fontsize=8.3, color='#cbd5e1', va='top', transform=ax.transAxes)

    p = os.path.join(ASSETS_DIR, 'post4_slide_2.png')
    plt.savefig(p, dpi=DPI, facecolor=BG)
    plt.close()
    return p


# ==============================================================================
# SLIDE 3: HOW WE FIXED Q30, Q38, Q40 WITHOUT HARDCODING
# ==============================================================================
def make_slide_3():
    fig, ax = new_slide(3)
    add_pill(ax, 0.01, 0.925, 0.56, 0.045, "ROOT-CAUSE BUG FIXES", "#451a03", "#f59e0b", "#fde68a", fs=8.5)

    ax.text(0.01, 0.87, "3 Fixes That Closed Every\nSQL & Mixed Failure", fontsize=20, weight='bold',
            color='#f8fafc', va='top', linespacing=1.15, transform=ax.transAxes)
    ax.text(0.01, 0.74, "Every fix generalizes across the NHTSA database with\nzero hardcoded question IDs or recall overrides.",
            fontsize=9.5, color='#94a3b8', va='top', linespacing=1.35, transform=ax.transAxes)

    fixes = [
        (0.46, 0.175, "#34d399", "#6ee7b7", "Q30: Compound SQL Formatting (0% to 100%)",
         "KTM SQL already computed 285 complaints + 18 recalls, but skipped 18\ndue to a rigid string check. Flag-based formatting (wants_recalls)\nnow prints both verified metrics on every compound query."),
        (0.245, 0.175, "#38bdf8", "#7dd3fc", "Q38: Relevance-Ranked Recalls (85% to 100%)",
         "Sorting by CAMPNO DESC let 2025 recalls crowd out Ford F-150 Recall\n20V332000. Scoring COMPNAME, defect keywords, year overlap, and row\nbreadth moved 20V332000 straight to the #1 slot."),
        (0.03, 0.175, "#f59e0b", "#fde68a", "Q40: Dual-Year Recall Matching (85% to 100%)",
         "Hyundai Recalls 15V568000 & 17V226000 were announced in 2015/2017\n(RCDATE) for MY 2011-2014 cars. Matching either YEARTXT OR RCDATE\nrecovered both landmark Theta II engine campaigns cleanly."),
    ]
    for by, bh, edge, tc, title, body in fixes:
        add_card(ax, 0.01, by, 0.98, bh, edge=edge, bg=CARD, lw=1.25)
        ax.text(0.045, by + bh - 0.028, title, fontsize=10.2, weight='bold', color=tc, va='top', transform=ax.transAxes)
        ax.text(0.045, by + bh - 0.068, body, fontsize=8.4, color='#cbd5e1', va='top', linespacing=1.38, transform=ax.transAxes)

    p = os.path.join(ASSETS_DIR, 'post4_slide_3.png')
    plt.savefig(p, dpi=DPI, facecolor=BG)
    plt.close()
    return p


# ==============================================================================
# SLIDE 4: TESTING GUARDRAILS & FEATURE FREEZE SUMMARY (NO COMMENTS BOX)
# ==============================================================================
def make_slide_4():
    fig, ax = new_slide(4)
    add_pill(ax, 0.01, 0.925, 0.60, 0.045, "PRODUCTION READINESS CHECKLIST", "#083344", "#06b6d4", "#a5f3fc", fs=8.4)

    ax.text(0.01, 0.87, "Locked, Tested & Verified\nAcross 1M+ Records", fontsize=20, weight='bold',
            color='#f8fafc', va='top', linespacing=1.15, transform=ax.transAxes)
    ax.text(0.01, 0.74, "Automated regression tests protect routing, SQL filters, and\ncitation auditing before shipping to engineering teams.",
            fontsize=9.5, color='#94a3b8', va='top', linespacing=1.35, transform=ax.transAxes)

    cards = [
        (0.46, 0.175, "#6366f1", "#c7d2fe", "1. 8 Automated Pytest Guardrails (4.21s)",
         "Verifies sql/text/hybrid intent routing, word-boundary regex guards\n('model years' != Model Y), clause-scoped filters, compound counts,\nand DuckDB rejection of fabricated CMPLID/CAMPNO citations."),
        (0.245, 0.175, "#10b981", "#6ee7b7", "2. Database-Verified Truth Across Docs & Code",
         "Audited DuckDB totals directly: 1,006,636 complaints (5,591 motorcycles\nat 5.72% crash rate) and 209,408 recall entries (303 motorcycle campaigns)."),
        (0.03, 0.175, "#a855f7", "#d8b4fe", "3. Zero Hardcoding, Deterministic Routing",
         "Kept the production surface lean by dropping experimental clustering and\nenforcing general SQL scoring + citation verification at ~233 ms latency."),
    ]
    for by, bh, edge, tc, title, body in cards:
        add_card(ax, 0.01, by, 0.98, bh, edge=edge, bg=CARD, lw=1.25)
        ax.text(0.045, by + bh - 0.028, title, fontsize=10.2, weight='bold', color=tc, va='top', transform=ax.transAxes)
        ax.text(0.045, by + bh - 0.068, body, fontsize=8.4, color='#cbd5e1', va='top', linespacing=1.38, transform=ax.transAxes)

    p = os.path.join(ASSETS_DIR, 'post4_slide_4.png')
    plt.savefig(p, dpi=DPI, facecolor=BG)
    plt.close()
    return p


def build_pdf_carousel(slide_paths, out_pdf):
    images = [Image.open(p).convert("RGB") for p in slide_paths]
    images[0].save(out_pdf, save_all=True, append_images=images[1:])
    print(f"Built 4-slide PDF carousel: {out_pdf}")


if __name__ == "__main__":
    slides = [make_slide_1(), make_slide_2(), make_slide_3(), make_slide_4()]
    pdf_path = os.path.join(ASSETS_DIR, 'LinkedIn_Post_4_Carousel.pdf')
    build_pdf_carousel(slides, pdf_path)

    shutil.copy2(pdf_path, os.path.join(DESKTOP_DIR, 'LinkedIn_Post_4_Carousel.pdf'))
    shutil.copy2(pdf_path, os.path.join(SEM3_DIR, 'LinkedIn_Post_4_Carousel.pdf'))
    for i, sp in enumerate(slides, 1):
        shutil.copy2(sp, os.path.join(ARTIFACT_DIR, f'post4_slide_{i}.png'))
        shutil.copy2(sp, os.path.join(DESKTOP_DIR, f'LinkedIn_Post_4_Slide_{i}.png'))
    print("Synced LinkedIn_Post_4_Carousel.pdf and all 4 slides!")
