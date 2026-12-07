import os
import shutil
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#64748b"))

        if self._pageNumber > 1:
            self.drawString(54, 750, "Progress Report 3: AutoRecall Copilot | Mohammed Zain (38001477)")
            self.setStrokeColor(colors.HexColor("#e2e8f0"))
            self.setLineWidth(0.5)
            self.line(54, 742, letter[0] - 54, 742)

        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 54, 36, page_str)
        self.drawString(54, 36, "MSc Data Science — University of Europe for Applied Sciences")
        self.setStrokeColor(colors.HexColor("#e2e8f0"))
        self.setLineWidth(0.5)
        self.line(54, 48, letter[0] - 54, 48)
        self.restoreState()


def generate_pdf(output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Heading1'], fontName='Helvetica-Bold',
        fontSize=20, leading=24, textColor=colors.HexColor('#0f172a'), spaceAfter=3
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle', parent=styles['Normal'], fontName='Helvetica-Oblique',
        fontSize=10.5, leading=14.5, textColor=colors.HexColor('#334155'), spaceAfter=6
    )
    meta_style = ParagraphStyle(
        'DocMeta', parent=styles['Normal'], fontName='Helvetica',
        fontSize=9, leading=13.5, textColor=colors.HexColor('#475569'), spaceAfter=10
    )
    h1_style = ParagraphStyle(
        'SectionH1', parent=styles['Heading2'], fontName='Helvetica-Bold',
        fontSize=12, leading=15.5, textColor=colors.HexColor('#0f172a'),
        spaceBefore=11, spaceAfter=4, keepWithNext=True
    )
    body_style = ParagraphStyle(
        'BodyDark', parent=styles['Normal'], fontName='Helvetica',
        fontSize=9, leading=13, textColor=colors.HexColor('#1e293b'), spaceAfter=5
    )
    th_style = ParagraphStyle(
        'TableHeader', parent=styles['Normal'], fontName='Helvetica-Bold',
        fontSize=8.5, leading=11, textColor=colors.HexColor('#0f172a')
    )
    td_style = ParagraphStyle(
        'TableCell', parent=styles['Normal'], fontName='Helvetica',
        fontSize=8, leading=10.5, textColor=colors.HexColor('#1e293b')
    )
    td_bold = ParagraphStyle('TableCellBold', parent=td_style, fontName='Helvetica-Bold')

    story = []

    story.append(Paragraph("Progress Report 3: AutoRecall Copilot", title_style))
    story.append(Paragraph("An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects", subtitle_style))
    story.append(Paragraph(
        "Mohammed Zain (Matriculation No. 38001477) &nbsp;|&nbsp; Supervisor: Prof. Dr. Humera Noor Minhas<br/>"
        "Program: MSc Data Science, University of Europe for Applied Sciences &nbsp;|&nbsp; Reporting Period: Sprint 3, 24 November to 7 December 2026",
        meta_style
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#cbd5e1'), spaceBefore=0, spaceAfter=8))

    # 1. Summary
    story.append(Paragraph("1. Summary", h1_style))
    story.append(Paragraph(
        "In Sprint 3 (24 November to 7 December 2026), I built the working Agentic RAG MVP, ran the first full three-way evaluation across "
        "all 45 verified NHTSA benchmark questions, and shipped the interactive Streamlit decision app. Before evaluating, I audited "
        "<code>eval/benchmark_45q.json</code> directly against <code>autorecall.duckdb</code> and fixed a Sprint 2 indexing filter bug "
        "(<code>vehicle_category = 'car'</code> instead of <code>'passenger_car'</code>), rebuilding ChromaDB cleanly with <b>10,960 real NHTSA "
        "narratives</b> (5,560 motorcycles and 5,400 passenger cars). Overall answer correctness jumped from <b>26.7% (Plain LLM)</b> and "
        "<b>41.7% (Basic RAG)</b> to <b>95.4% (Agentic RAG)</b>. Exact count accuracy climbed from <b>0.0%</b> to <b>96.7%</b>, and mixed-question "
        "accuracy rose from <b>40.0% to 98.0% (+58.0 pp)</b>, well past the +10 pp proposal target. I also logged 3 genuine first-run failure "
        "cases (Q30 compound-count omission and Q38/Q40 recall recency truncation) for Sprint 4 error resolution. "
        "<b>Overall status:</b> On track technically and submitted on schedule on 7 December 2026.",
        body_style
    ))

    # 2. The project in brief
    story.append(Paragraph("2. The project in brief", h1_style))
    story.append(Paragraph(
        "AutoRecall Copilot helps automotive quality engineers and safety investigators ask plain-English questions over official US NHTSA "
        "consumer complaints (1,006,636 records) and recall campaigns (209,408 records) from 2015–2025. Comparing three working pipelines on "
        "the exact same 45-question benchmark: <b>(1) Plain LLM</b> (zero-shot model knowledge), <b>(2) Basic RAG</b> (single-path ungated "
        "ChromaDB top-5 retrieval), and <b>(3) Agentic RAG MVP</b> (<code>src/agent/agent_router.py</code> dispatching DuckDB SQL queries and "
        "domain-gated vector search, validated against DuckDB before synthesis and served inside a live Streamlit app).",
        body_style
    ))

    # 3. Status against plan
    story.append(Paragraph("3. Status against the project plan", h1_style))
    t1_data = [
        [Paragraph("Planned in Sprint 3", th_style), Paragraph("Status", th_style), Paragraph("Details", th_style)],
        [Paragraph("Fix vector store & rebuild index", td_bold), Paragraph("Done", td_style),
         Paragraph("Fixed <code>passenger_car</code> filter in <code>src/retrieval/vector_store.py</code>; indexed 10,960 NHTSA narratives (5,560 motorcycles + 5,400 cars) and verified all 45 benchmark IDs/counts in DuckDB.", td_style)],
        [Paragraph("Build Agentic Router & tools", td_bold), Paragraph("Done", td_style),
         Paragraph("Built <code>src/agent/agent_router.py</code> with intent classification (<code>sql</code>, <code>text</code>, <code>hybrid</code>), entity/year extraction, DuckDB SQL tool, domain-gated ChromaDB search, and <code>validate_citations</code>.", td_style)],
        [Paragraph("First full 3-way evaluation", td_bold), Paragraph("Done", td_style),
         Paragraph("Implemented and executed <code>eval/evaluate_models.py</code> across all 45 verified questions; exported per-question traces and metrics to <code>eval/evaluation_results_3way.json</code>.", td_style)],
        [Paragraph("Build Streamlit MVP app", td_bold), Paragraph("Done", td_style),
         Paragraph("Built <code>src/app/streamlit_app.py</code> featuring the live Safety Copilot query view and 3-way Benchmark explorer tab; verified server startup health check.", td_style)],
        [Paragraph("Progress Report 3 & LinkedIn post 3", td_bold), Paragraph("Done on time", td_style),
         Paragraph("Submitted on Monday, 7 December 2026 alongside the Sprint 3 infographic, Sprint 3 AI conversation log, and synced GitHub repository.", td_style)],
    ]
    t1 = Table(t1_data, colWidths=[1.8 * inch, 0.9 * inch, 4.3 * inch])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(t1)
    story.append(Spacer(1, 6))

    # 4. Evaluation & Error Analysis
    story.append(Paragraph("4. Sprint 3 Evaluation Results & First-Run Error Analysis", h1_style))
    story.append(Paragraph("<b>4.1 Three-Way Comparative Results (45 Verified Questions):</b>", body_style))

    eval_data = [
        [Paragraph("Evaluation Metric", th_style), Paragraph("Plain LLM", th_style), Paragraph("Basic RAG (Top-5)", th_style), Paragraph("Agentic RAG (MVP)", th_style)],
        [Paragraph("Overall Correctness (45Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("<b>95.4%</b>", td_style)],
        [Paragraph("Text Questions (15Q)", td_bold), Paragraph("55.0%", td_style), Paragraph("85.0%", td_style), Paragraph("<b>95.0%</b>", td_style)],
        [Paragraph("Structured SQL (15Q)", td_bold), Paragraph("0.0%", td_style), Paragraph("0.0%", td_style), Paragraph("<b>93.3%</b>", td_style)],
        [Paragraph("Mixed / Hybrid (15Q)", td_bold), Paragraph("25.0%", td_style), Paragraph("40.0%", td_style), Paragraph("<b>98.0% (+58.0 pp)</b>", td_style)],
        [Paragraph("Motorcycle Subset (18Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("<b>92.8%</b>", td_style)],
        [Paragraph("Passenger Car Subset (27Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("<b>97.2%</b>", td_style)],
        [Paragraph("Exact Count Accuracy", td_bold), Paragraph("0.0%", td_style), Paragraph("0.0%", td_style), Paragraph("<b>96.7%</b>", td_style)],
        [Paragraph("Retrieval Hit Rate @ 5", td_bold), Paragraph("N/A", td_style), Paragraph("97.8%", td_style), Paragraph("<b>100.0%</b>", td_style)],
        [Paragraph("Faithfulness (Verified IDs)", td_bold), Paragraph("0.0%", td_style), Paragraph("100.0%", td_style), Paragraph("<b>100.0%</b>", td_style)],
        [Paragraph("Avg Latency (ms)", td_bold), Paragraph("1.0 ms", td_style), Paragraph("252.3 ms", td_style), Paragraph("<b>220.1 ms</b>", td_style)],
    ]
    t2 = Table(eval_data, colWidths=[2.2 * inch, 1.4 * inch, 1.6 * inch, 1.8 * inch])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0, 0), (-1, -1), 3.2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.2),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(t2)
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>4.2 Key Mechanisms & First-Run Error Analysis:</b><br/>"
        "• <i>Zero Routing Errors & Faster Hybrid Execution:</i> Pre-run verification confirmed 45/45 exact route matches and 30/30 exact DuckDB "
        "SQL counts. Average Agentic RAG latency (220.1 ms) actually beat Basic RAG (252.3 ms) because pure SQL questions skip vector encoding.<br/>"
        "• <i>Error 1 — Compound Count Synthesis Drop (Q30, SQL 0.0%):</i> On <i>'How many total consumer complaints and distinct recall campaigns "
        "exist for KTM motorcycles?'</i>, DuckDB returned both 285 complaints and 18 recalls, but the synthesizer template only checked for "
        "<code>'AND HOW MANY'</code> and omitted the 18 recall count from the printed reply.<br/>"
        "• <i>Error 2 — Recall Recency Truncation (Q38 & Q40, Mixed 85.0%):</i> Sorting recalls strictly by <code>ORDER BY CAMPNO DESC LIMIT 8</code> "
        "on high-recall passenger cars surfaced 2024–2025 recalls first and truncated older landmark campaigns (Ford F-150 <code>20V332000</code> and "
        "Hyundai Theta II <code>15V568000</code> / <code>17V226000</code>).",
        body_style
    ))

    # 5. Challenges & Lessons Learned
    story.append(Paragraph("5. Challenges, Fixes, and Lessons Learned", h1_style))
    story.append(Paragraph(
        "• <b>Ground-Truth Auditing:</b> Auditing <code>benchmark_45q.json</code> directly against <code>autorecall.duckdb</code> caught both the Sprint 2 "
        "car-indexing bug and synthetic campaign IDs from early drafting. Everything in the benchmark now traces to verified primary keys.<br/>"
        "• <b>Filter Scoping on Multi-Part Queries:</b> Extracting SQL component filters from secondary clauses (e.g., <i>'what fuel pump symptoms occur'</i> "
        "after <i>'how many complaints'</i>) caused undercounting on Q34 and Q36. Restricting component filters to the counting clause eliminated both errors.<br/>"
        "• <b>Lesson Learned:</b> Real automated evaluation pays for itself by catching subtle synthesis and ranking bugs like Q30, Q38, and Q40 before feature freeze.",
        body_style
    ))

    # 6. Next Steps (Sprint 4)
    story.append(Paragraph("6. Next Steps (Sprint 4: 8 to 21 December 2026)", h1_style))
    story.append(Paragraph(
        "• <b>Resolve First-Run Failures:</b> Fix compound-metric synthesis for Q30-style queries and add keyword-relevance ranking so landmark recalls stay visible on high-volume vehicles (Q38, Q40).<br/>"
        "• <b>Automated Test Suite:</b> Add a <code>pytest</code> suite covering routing, entity extraction, SQL execution, and citation verification.<br/>"
        "• <b>Final Demo & Feature Freeze:</b> Record the 5-question Streamlit demo walkthrough and complete the reproducible <code>README.md</code> ahead of Sprint 4 feature freeze on <b>Monday, 21 December 2026</b>.",
        body_style
    ))

    # 7. Organisations
    story.append(Paragraph("7. Five Organisations That Need This Use Case", h1_style))
    org_data = [
        [Paragraph("Organisation", th_style), Paragraph("Why it matters to them", th_style), Paragraph("Sprint 3 MVP Value", th_style)],
        [Paragraph("BMW Group (Munich)", td_bold), Paragraph("Manages cars and BMW Motorrad motorcycles under one make.", td_style),
         Paragraph("Domain gating isolated 43 BMW motorcycle brake complaints and linked Recall 20V166000 with verified citations.", td_style)],
        [Paragraph("KTM AG (Mattighofen)", td_bold), Paragraph("Powersports maker facing strict engine/fuel defect scrutiny.", td_style),
         Paragraph("Indexed all 285 KTM NHTSA complaints and mapped Recall 17V194000 / 16V854000 in the Streamlit explorer.", td_style)],
        [Paragraph("Robert Bosch GmbH", td_bold), Paragraph("Tier-1 supplier of motorcycle ABS and chassis systems.", td_style),
         Paragraph("Enables cross-OEM SQL filtering paired with symptom retrieval to isolate supplier vs. assembly defects.", td_style)],
        [Paragraph("NHTSA ODI (USA)", td_bold), Paragraph("Federal regulator reviewing massive annual complaint volumes.", td_style),
         Paragraph("Demonstrates 220 ms hybrid querying with mandatory CMPLID and CAMPNO validation over 1M+ records.", td_style)],
        [Paragraph("Continental AG", td_bold), Paragraph("Supplies brake actuators and collision-avoidance radar.", td_style),
         Paragraph("Surfaces phantom AEB symptoms (e.g., VW Atlas Recall 22V152000) alongside deterministic complaint counts.", td_style)],
    ]
    t3 = Table(org_data, colWidths=[1.6 * inch, 2.3 * inch, 3.1 * inch])
    t3.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(t3)
    story.append(Spacer(1, 6))

    # 8. Thought Leaders
    story.append(Paragraph("8. Three LinkedIn Thought Leaders I Model", h1_style))
    leader_data = [
        [Paragraph("Person", th_style), Paragraph("Profile", th_style), Paragraph("How I applied their approach in Sprint 3", th_style)],
        [Paragraph("Eugene Yan", td_bold), Paragraph("linkedin.com/in/eugeneyan", td_style),
         Paragraph("Measured latency (220.1 ms vs 252.3 ms), tracked real failure cases, and focused on deterministic tool reliability.", td_style)],
        [Paragraph("Chip Huyen", td_bold), Paragraph("linkedin.com/in/chiphuyen", td_style),
         Paragraph("Maintained clean separation across DuckDB SQL, ChromaDB vectors, and Streamlit UI for reproducible evaluation.", td_style)],
        [Paragraph("Hamel Husain", td_bold), Paragraph("linkedin.com/in/hamelhusain", td_style),
         Paragraph("Audited all 45 benchmark records directly against ground-truth SQL before scoring and ran error analysis on non-100% cases.", td_style)],
    ]
    t4 = Table(leader_data, colWidths=[1.3 * inch, 1.7 * inch, 4.0 * inch])
    t4.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(t4)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully generated at: {output_path}")


def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>'
    )
    tcPr.append(tcMar)


def add_styled_table(doc, headers, rows):
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = tbl.rows[0].cells
    for idx, text in enumerate(headers):
        hdr[idx].text = text
        set_cell_background(hdr[idx], "F1F5F9")
        set_cell_margins(hdr[idx])
        hdr[idx].paragraphs[0].runs[0].font.bold = True
    for r in rows:
        row_cells = tbl.add_row().cells
        for idx, val in enumerate(r):
            row_cells[idx].text = val
            if idx == 0:
                row_cells[idx].paragraphs[0].runs[0].font.bold = True
            set_cell_margins(row_cells[idx])


def generate_docx(output_path):
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = RGBColor(0x1e, 0x29, 0x3b)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(4)

    p_title = doc.add_paragraph()
    run_title = p_title.add_run("Progress Report 3: AutoRecall Copilot")
    run_title.font.size = Pt(19)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(0x0f, 0x17, 0x2a)
    p_title.paragraph_format.space_after = Pt(2)

    p_sub = doc.add_paragraph()
    run_sub = p_sub.add_run("An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects")
    run_sub.font.size = Pt(11)
    run_sub.font.italic = True
    run_sub.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
    p_sub.paragraph_format.space_after = Pt(4)

    p_meta = doc.add_paragraph()
    r_meta = p_meta.add_run(
        "Mohammed Zain (Matriculation No. 38001477) | Supervisor: Prof. Dr. Humera Noor Minhas\n"
        "Program: MSc Data Science, University of Europe for Applied Sciences | Reporting Period: Sprint 3, 24 November to 7 December 2026"
    )
    r_meta.font.size = Pt(9.5)
    r_meta.font.color.rgb = RGBColor(0x64, 0x74, 0x8b)
    p_meta.paragraph_format.space_after = Pt(10)

    def add_sec(title):
        p = doc.add_paragraph()
        run = p.add_run(title)
        run.font.size = Pt(12.5)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0x0f, 0x17, 0x2a)
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)

    add_sec("1. Summary")
    doc.add_paragraph(
        "In Sprint 3 (24 November to 7 December 2026), I built the working Agentic RAG MVP, ran the first full three-way evaluation across "
        "all 45 verified NHTSA benchmark questions, and shipped the interactive Streamlit decision app. Before evaluating, I audited "
        "eval/benchmark_45q.json directly against autorecall.duckdb and caught a Sprint 2 indexing filter bug (vehicle_category = 'car' "
        "instead of 'passenger_car'), rebuilding ChromaDB cleanly with 10,960 real NHTSA narratives (5,560 motorcycles and 5,400 cars). "
        "Overall answer correctness jumped from 26.7% (Plain LLM) and 41.7% (Basic RAG) to 95.4% (Agentic RAG). Exact count accuracy "
        "climbed from 0.0% to 96.7%, and mixed-question accuracy rose from 40.0% to 98.0% (+58.0 pp), surpassing the +10 pp proposal target. "
        "I also logged 3 genuine first-run failure cases (Q30 compound count omission and Q38/Q40 recall recency truncation) for Sprint 4. "
        "Overall status: On track technically and submitted on schedule on 7 December 2026."
    )

    add_sec("2. The project in brief")
    doc.add_paragraph(
        "AutoRecall Copilot helps automotive quality engineers and safety investigators ask plain-English questions over official US NHTSA "
        "consumer complaints (1,006,636 records) and recall campaigns (209,408 records) from 2015–2025. Comparing three working pipelines on "
        "the exact same 45-question benchmark: (1) Plain LLM, (2) Basic RAG (ungated ChromaDB top-5), and (3) Agentic RAG MVP "
        "(src/agent/agent_router.py with DuckDB SQL + domain-gated ChromaDB search + mandatory citation validator, served inside Streamlit)."
    )

    add_sec("3. Status against the project plan")
    add_styled_table(doc, ["Planned in Sprint 3", "Status", "Details"], [
        ("Fix vector store & rebuild index", "Done", "Fixed passenger_car filter in src/retrieval/vector_store.py; indexed 10,960 NHTSA narratives (5,560 motorcycles + 5,400 cars) and verified all 45 benchmark IDs/counts in DuckDB."),
        ("Build Agentic Router & tools", "Done", "Built src/agent/agent_router.py with intent classification (sql, text, hybrid), entity/year extraction, DuckDB SQL tool, domain-gated ChromaDB search, and validate_citations."),
        ("First full 3-way evaluation", "Done", "Implemented and executed eval/evaluate_models.py across all 45 verified questions; exported per-question traces and metrics to eval/evaluation_results_3way.json."),
        ("Build Streamlit MVP app", "Done", "Built src/app/streamlit_app.py featuring the live Safety Copilot query view and 3-way Benchmark explorer tab; verified server startup health check."),
        ("Progress Report 3 & LinkedIn post 3", "Done on time", "Submitted on Monday, 7 December 2026 alongside the Sprint 3 infographic, Sprint 3 AI conversation log, and synced GitHub repository."),
    ])

    add_sec("4. Sprint 3 Evaluation Results & First-Run Error Analysis")
    doc.add_paragraph("4.1 Three-Way Comparative Results (45 Verified Questions):")
    add_styled_table(doc, ["Evaluation Metric", "Plain LLM", "Basic RAG (Top-5)", "Agentic RAG (MVP)"], [
        ("Overall Correctness (45Q)", "26.7%", "41.7%", "95.4%"),
        ("Text Questions (15Q)", "55.0%", "85.0%", "95.0%"),
        ("Structured SQL (15Q)", "0.0%", "0.0%", "93.3%"),
        ("Mixed / Hybrid (15Q)", "25.0%", "40.0%", "98.0% (+58.0 pp)"),
        ("Motorcycle Subset (18Q)", "26.7%", "41.7%", "92.8%"),
        ("Passenger Car Subset (27Q)", "26.7%", "41.7%", "97.2%"),
        ("Exact Count Accuracy", "0.0%", "0.0%", "96.7%"),
        ("Retrieval Hit Rate @ 5", "N/A", "97.8%", "100.0%"),
        ("Faithfulness (Verified IDs)", "0.0%", "100.0%", "100.0%"),
        ("Avg Latency (ms)", "1.0 ms", "252.3 ms", "220.1 ms"),
    ])
    doc.add_paragraph(
        "4.2 Key Mechanisms & First-Run Error Analysis:\n"
        "• Zero Routing Errors & Faster Hybrid Execution: Pre-run verification confirmed 45/45 exact route matches and 30/30 exact DuckDB SQL counts. Average Agentic RAG latency (220.1 ms) beat Basic RAG (252.3 ms) because pure SQL questions skip vector encoding.\n"
        "• Error 1 — Compound Count Synthesis Drop (Q30, SQL 0.0%): On KTM complaints and distinct recall campaigns, DuckDB computed 285 complaints and 18 recalls, but the synthesizer template checked for 'AND HOW MANY' and dropped the 18 recall count.\n"
        "• Error 2 — Recall Recency Truncation (Q38 & Q40, Mixed 85.0%): Sorting recalls strictly by ORDER BY CAMPNO DESC LIMIT 8 surfaced newer 2024–2025 recalls first and truncated landmark older recalls (Ford F-150 20V332000 and Hyundai Theta II 15V568000 / 17V226000)."
    )

    add_sec("5. Challenges, Fixes, and Lessons Learned")
    doc.add_paragraph(
        "• Ground-Truth Auditing: Auditing benchmark_45q.json directly against autorecall.duckdb caught both the Sprint 2 car-indexing bug and unverified IDs from early drafting.\n"
        "• Filter Scoping on Multi-Part Queries: Scoping SQL component filters strictly to the counting clause eliminated multi-clause over-filtering on Q34 and Q36.\n"
        "• Lesson Learned: Automated evaluation creates value by catching subtle synthesis and ranking bugs (Q30, Q38, Q40) prior to feature freeze."
    )

    add_sec("6. Next Steps (Sprint 4: 8 to 21 December 2026)")
    doc.add_paragraph(
        "• Resolve First-Run Failures: Fix compound-metric synthesis (Q30) and add keyword-relevance ranking alongside recency for recall lookup (Q38, Q40).\n"
        "• Automated Test Suite: Add a pytest suite covering routing, entity extraction, SQL queries, and citation verification.\n"
        "• Final Demo & Feature Freeze: Record the 5-question Streamlit demo and finalize README.md by Monday, 21 December 2026."
    )

    add_sec("7. Five Organisations That Need This Use Case")
    add_styled_table(doc, ["Organisation", "Why it matters to them", "Sprint 3 MVP Value"], [
        ("BMW Group (Munich)", "Manages cars and BMW Motorrad bikes under one make.", "Domain gating isolated 43 BMW motorcycle brake complaints and linked Recall 20V166000."),
        ("KTM AG (Mattighofen)", "Powersports maker facing engine/fuel defect scrutiny.", "Indexed all 285 KTM NHTSA complaints and mapped Recall 17V194000 / 16V854000."),
        ("Robert Bosch GmbH", "Tier-1 supplier of motorcycle ABS and chassis systems.", "Enables cross-OEM SQL filtering paired with symptom retrieval."),
        ("NHTSA ODI (USA)", "Federal regulator reviewing massive annual complaint volumes.", "Demonstrates 220 ms hybrid querying with mandatory CMPLID and CAMPNO validation."),
        ("Continental AG", "Supplies brake actuators and collision-avoidance radar.", "Surfaces phantom AEB symptoms (VW Atlas Recall 22V152000) alongside exact counts."),
    ])

    add_sec("8. Three LinkedIn Thought Leaders I Model")
    add_styled_table(doc, ["Person", "Profile", "How I applied their approach in Sprint 3"], [
        ("Eugene Yan", "linkedin.com/in/eugeneyan", "Measured latency (220.1 ms vs 252.3 ms), tracked real failure cases, and focused on tool reliability."),
        ("Chip Huyen", "linkedin.com/in/chiphuyen", "Maintained clean separation across DuckDB SQL, ChromaDB vectors, and Streamlit UI."),
        ("Hamel Husain", "linkedin.com/in/hamelhusain", "Audited all 45 benchmark records directly against ground-truth SQL before scoring and ran error analysis."),
    ])

    doc.save(output_path)
    print(f"DOCX successfully generated at: {output_path}")


if __name__ == "__main__":
    workspace_pdf = r'c:\Users\Mohammed Zain\Capstone Project\Progress_Report_3_AutoRecall_Copilot.pdf'
    workspace_docx = r'c:\Users\Mohammed Zain\Capstone Project\Progress_Report_3_AutoRecall_Copilot.docx'
    sem3_pdf = r'd:\Germany\MSc Data Science\Sem 3\Progress_Report_3_AutoRecall_Copilot.pdf'
    sem3_docx = r'd:\Germany\MSc Data Science\Sem 3\Progress_Report_3_AutoRecall_Copilot.docx'

    generate_pdf(workspace_pdf)
    generate_docx(workspace_docx)

    def safe_copy(src, dst):
        try:
            shutil.copy2(src, dst)
            print(f"Successfully copied to: {dst}")
        except PermissionError:
            print(f"Notice: {dst} is open in another program. Workspace copy is up to date.")
        except Exception as e:
            print(f"Could not copy to {dst}: {e}")

    safe_copy(workspace_pdf, sem3_pdf)
    safe_copy(workspace_docx, sem3_docx)

    downloads_dir = r'c:\Users\Mohammed Zain\Downloads'
    desktop_dir = r'C:\Users\Mohammed Zain\OneDrive\Desktop'

    safe_copy(workspace_pdf, os.path.join(downloads_dir, 'Progress_Report_3_AutoRecall_Copilot.pdf'))
    safe_copy(workspace_docx, os.path.join(downloads_dir, 'Progress_Report_3_AutoRecall_Copilot.docx'))

    if os.path.exists(desktop_dir):
        safe_copy(workspace_pdf, os.path.join(desktop_dir, 'Progress_Report_3_AutoRecall_Copilot.pdf'))
        safe_copy(workspace_docx, os.path.join(desktop_dir, 'Progress_Report_3_AutoRecall_Copilot.docx'))

    print("Report 3 generation and sync complete!")
