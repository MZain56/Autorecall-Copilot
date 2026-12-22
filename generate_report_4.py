import os
import shutil
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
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
            self.drawString(54, 750, "Progress Report 4: AutoRecall Copilot | Mohammed Zain (38001477)")
            self.setStrokeColor(colors.HexColor("#e2e8f0"))
            self.setLineWidth(0.5)
            self.line(54, 742, letter[0] - 54, 742)

        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 54, 36, page_str)
        self.drawString(54, 36, "MSc Data Science - University of Europe for Applied Sciences")
        self.setStrokeColor(colors.HexColor("#e2e8f0"))
        self.setLineWidth(0.5)
        self.line(54, 48, letter[0] - 54, 48)
        self.restoreState()


def generate_pdf(output_path):
    doc = SimpleDocTemplate(
        output_path, pagesize=letter, leftMargin=54, rightMargin=54, topMargin=54, bottomMargin=54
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
        fontSize=9.2, leading=13.2, textColor=colors.HexColor('#1e293b'), spaceAfter=5
    )
    th_style = ParagraphStyle(
        'TableHeader', parent=styles['Normal'], fontName='Helvetica-Bold',
        fontSize=8.5, leading=11, textColor=colors.HexColor('#0f172a')
    )
    td_style = ParagraphStyle(
        'TableCell', parent=styles['Normal'], fontName='Helvetica',
        fontSize=8.2, leading=11, textColor=colors.HexColor('#1e293b')
    )
    td_bold = ParagraphStyle('TableCellBold', parent=td_style, fontName='Helvetica-Bold')

    story = []

    story.append(Paragraph("Progress Report 4: AutoRecall Copilot", title_style))
    story.append(Paragraph("An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects", subtitle_style))
    story.append(Paragraph(
        "Mohammed Zain (Matriculation No. 38001477) &nbsp;|&nbsp; Supervisor: Prof. Dr. Humera Noor Minhas<br/>"
        "Program: MSc Data Science, University of Europe for Applied Sciences<br/>"
        "Reporting period: Sprint 4, 8 to 21 December 2026",
        meta_style
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#cbd5e1'), spaceBefore=0, spaceAfter=8))

    story.append(Paragraph("1. Summary", h1_style))
    story.append(Paragraph(
        "Sprint 4 was my feature-freeze sprint. I had to fix the bugs I logged at the end of Sprint 3, which were Q30 and a pair of "
        "recall-ranking problems (Q38 and Q40). I also had to add automated tests, update README.md and run the final 45-question evaluation "
        "before locking the code for my January report and demo.",
        body_style
    ))
    story.append(Paragraph(
        "When I went back into src/agent/agent_router.py, both root causes were easy to trace. For Q30, DuckDB already returned both numbers "
        "for KTM (285 complaints and 18 recalls). The problem was the answer template, which looked for an exact phrase. I changed it to check "
        "whether a recall query also asks for complaints.",
        body_style
    ))
    story.append(Paragraph(
        "For Q38 and Q40, ORDER BY CAMPNO DESC LIMIT 8 let 2024 and 2025 campaigns push older landmark recalls past the top 8 rows. These were "
        "20V332000 (Ford F-150) and 15V568000 / 17V226000 (Hyundai Sonata/Santa Fe). I replaced the ordering with a small SQL relevance score "
        "that checks COMPNAME matches, defect keyword hits, model-year / recall-year overlap and campaign breadth. All three campaigns came back "
        "into the top results, and I did not hardcode any question IDs.",
        body_style
    ))
    story.append(Paragraph(
        "I then added 8 pytest checks in tests/test_agent_router.py, and all 8 pass in 5.49 seconds. After that I re-ran "
        "eval/evaluate_models.py on all 45 questions. Agentic RAG went from 95.4% to 98.3% overall. It scored 100.0% on the 15 SQL questions "
        "and on the 15 mixed questions, where it is 60.0 percentage points ahead of Basic RAG (40.0%). Exact count accuracy was 100.0% across "
        "all 30 quantitative checks, with 100.0% verified CMPLID and CAMPNO citations.",
        body_style
    ))
    story.append(Paragraph(
        "I skipped the optional topic clustering. This keeps the must-have pipeline stable at feature freeze, as I planned in my proposal.",
        body_style
    ))

    story.append(Paragraph("2. Project overview", h1_style))
    story.append(Paragraph(
        "AutoRecall Copilot helps quality and safety engineers search NHTSA data from 2015 to 2025 with plain English questions. The data has "
        "1,006,636 consumer complaints and 209,408 recall entries. Every number and record ID is checked directly against the official federal "
        "tables (autorecall.duckdb).",
        body_style
    ))
    story.append(Paragraph(
        "The final benchmark runs the same 45 questions (eval/benchmark_45q.json) on each setup. The first is a Plain LLM, a zero-shot parametric "
        "baseline with no database or vector lookup. Basic RAG uses single-path ChromaDB top-5 semantic search, without SQL tools or vehicle-type filtering.",
        body_style
    ))
    story.append(Paragraph(
        "The last is Agentic RAG (v1.0 Feature Freeze). It routes each query to DuckDB SQL or domain-gated ChromaDB, and to both when needed. "
        "It ranks recalls by component and year relevance. Before replying, it checks every cited CMPLID and CAMPNO against DuckDB.",
        body_style
    ))

    story.append(Paragraph("3. Sprint 4 plan vs. actual progress", h1_style))
    s4_data = [
        [Paragraph("Planned task", th_style), Paragraph("Status", th_style), Paragraph("Notes", th_style)],
        [Paragraph("Fix Sprint 3 bugs (Q30, Q38, Q40)", td_bold), Paragraph("Done", td_style),
         Paragraph("Fixed compound-count synthesis (Q30). Replaced CAMPNO DESC with SQL ranking on component and keyword matches plus year overlap (Q38, Q40) in src/agent/agent_router.py.", td_style)],
        [Paragraph("Write automated pytest tests", td_bold), Paragraph("Done", td_style),
         Paragraph("Added 8 unit and integration tests in tests/test_agent_router.py. They cover routing, word-boundary parsing, clause scoping, SQL counts, recall ranking and fake-ID rejection (8 passed in 5.49s).", td_style)],
        [Paragraph("Run final 3-way evaluation", td_bold), Paragraph("Done", td_style),
         Paragraph("Re-ran eval/evaluate_models.py on all 45 questions and saved the new numbers to eval/evaluation_results_3way.json.", td_style)],
        [Paragraph("Update README.md and freeze features", td_bold), Paragraph("Done", td_style),
         Paragraph("Updated README.md with verified dataset totals, test steps, a repo map and the final Sprint 4 benchmark table. Locked core features for report writing.", td_style)],
        [Paragraph("Optional topic grouping", td_bold), Paragraph("Skipped", td_style),
         Paragraph("Dropped under the proposal's scope rules to keep the feature freeze clean before the 4 January final report.", td_style)],
    ]
    t1 = Table(s4_data, colWidths=[150, 58, 296], repeatRows=1)
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t1)

    story.append(Paragraph("4. Final evaluation results and error fixes", h1_style))
    story.append(Paragraph("Three-way comparison at feature freeze (eval/evaluate_models.py, 45 questions):", body_style))

    eval_data = [
        [Paragraph("Metric", th_style), Paragraph("Plain LLM", th_style), Paragraph("Basic RAG (Top-5)", th_style), Paragraph("Agentic RAG (v1.0)", th_style)],
        [Paragraph("Overall correctness (45Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("98.3%", td_style)],
        [Paragraph("Text questions (15Q)", td_bold), Paragraph("55.0%", td_style), Paragraph("85.0%", td_style), Paragraph("95.0%", td_style)],
        [Paragraph("SQL count questions (15Q)", td_bold), Paragraph("0.0%", td_style), Paragraph("0.0%", td_style), Paragraph("100.0%", td_style)],
        [Paragraph("Mixed questions (15Q)", td_bold), Paragraph("25.0%", td_style), Paragraph("40.0%", td_style), Paragraph("100.0% (+60.0 pp)", td_style)],
        [Paragraph("Motorcycle subset (18Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("98.3%", td_style)],
        [Paragraph("Passenger car subset (27Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("98.3%", td_style)],
        [Paragraph("Exact count accuracy", td_bold), Paragraph("0.0%", td_style), Paragraph("0.0%", td_style), Paragraph("100.0%", td_style)],
        [Paragraph("Hit rate @ 5", td_bold), Paragraph("N/A", td_style), Paragraph("97.8%", td_style), Paragraph("100.0%", td_style)],
        [Paragraph("Verified citations", td_bold), Paragraph("0.0%", td_style), Paragraph("100.0%", td_style), Paragraph("100.0%", td_style)],
        [Paragraph("Average latency", td_bold), Paragraph("1.0 ms", td_style), Paragraph("260.3 ms", td_style), Paragraph("232.7 ms", td_style)],
    ]
    t2 = Table(eval_data, colWidths=[165, 95, 115, 129], repeatRows=1)
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('BACKGROUND', (3, 1), (3, -1), colors.HexColor('#f8fafc')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t2)
    story.append(Spacer(1, 5))

    story.append(Paragraph("All three issues flagged in Sprint 3 now pass at 100.0%.", body_style))
    story.append(Paragraph(
        "Q30 (KTM complaints and recalls) went from 0.0% to 100.0%. _synthesize_grounded_answer now prints "
        "complaint_count (285) and recall_campaign_count (18) whenever wants_recalls is set alongside complaints.",
        body_style
    ))
    story.append(Paragraph(
        "Q38 (Ford F-150 master cylinder brake defect) went from 85.0% to 100.0%. Recalls are now scored by "
        "COMPNAME match, keyword hits (MASTER CYLINDER, BRAK), year overlap (2015-2020) and row count. This moved Campaign 20V332000 to #1, ahead of the 2025 campaigns.",
        body_style
    ))
    story.append(Paragraph(
        "Q40 (Hyundai Sonata and Santa Fe engines) went from 85.0% to 100.0%. Grouping by CAMPNO and matching both model-year and launch-year (RCDATE) "
        "overlap brought up 17V226000 and 15V568000 alongside 20V746000.",
        body_style
    ))
    story.append(Paragraph(
        "The remaining 1.7% gap comes from the 15 pure text questions, which score 0.95 each under the fixed rubric.",
        body_style
    ))

    story.append(Paragraph("5. Problems and edge cases solved", h1_style))
    story.append(Paragraph(
        "Checking why Hyundai recalls 15V568000 and 17V226000 were missed showed me an NHTSA schema quirk I had not noticed before. "
        "The recalls were announced in 2015 and 2017 (RCDATE = 20150910 and 20170331), and they come up constantly in owner complaints from 2015 to 2019. "
        "Their YEARTXT rows, however, list MY 2011-2014 vehicles. A strict filter on YEARTXT BETWEEN 2015 AND 2019 would have removed both campaigns. "
        "Scoring either model-year overlap or announcement-year overlap solved this across the mixed queries (15/15 recall matches).",
        body_style
    ))
    story.append(Paragraph(
        "I also noticed that README.md still had two draft numbers from Sprint 1, from before the full NHTSA load: 650,000+ complaints and a 1.40% motorcycle recall share. "
        "I checked autorecall.duckdb again. It has 5,591 motorcycle complaints and 1,001,045 car complaints. Motorcycles make up 2,805 of the 209,408 recall rows (1.34%). "
        "I updated README.md so every number matches the database.",
        body_style
    ))

    story.append(Paragraph("6. Next steps: final report and presentation (22 December 2026 to 18 January 2027)", h1_style))
    story.append(Paragraph(
        "Write the final report (due 4 January 2027). I will export the final 3-way evaluation tables, per-category breakdowns, the Sprint 3 to 4 error analysis "
        "and system architecture diagrams into the capstone report.",
        body_style
    ))
    story.append(Paragraph(
        "Record the presentation and elevator pitch (due 18 January 2027). I will build the slide deck and record a 15 to 20 minute on-camera presentation "
        "with a live walkthrough of 5 safety questions in Streamlit (src/app/streamlit_app.py). I will also record an elevator pitch video of up to 2 minutes, "
        "then upload everything with viewer access for humera.noor@gmail.com.",
        body_style
    ))

    story.append(Paragraph("7. Five organisations that need this", h1_style))
    org_data = [
        [Paragraph("Organisation", th_style), Paragraph("Why it matters to them", th_style), Paragraph("How Sprint 4 helps", th_style)],
        [Paragraph("BMW Group (Munich)", td_bold), Paragraph("Manages car and motorcycle complaints under the same brand name.", td_style),
         Paragraph("Automated pytest checks now lock in motorcycle domain gating and word-boundary regex parsing, so model filters stay intact.", td_style)],
        [Paragraph("KTM AG (Mattighofen)", td_bold), Paragraph("Tracks smaller powersports complaint volumes alongside recalls.", td_style),
         Paragraph("The Q30 fix prints total filings (285) and distinct recall campaigns (18) in one SQL pass (~233 ms).", td_style)],
        [Paragraph("Ford Motor Company", td_bold), Paragraph("Runs dozens of newer recall campaigns alongside older large-volume recalls.", td_style),
         Paragraph("Relevance ranking now puts landmark defect campaigns (20V332000 master cylinder) first, above the 2025 alerts.", td_style)],
        [Paragraph("Hyundai Motor Group", td_bold), Paragraph("Faces multi-year engine defect trails across older and newer model years.", td_style),
         Paragraph("Matching both YEARTXT and RCDATE years recovers 15V568000 and 17V226000 alongside 20V746000.", td_style)],
        [Paragraph("NHTSA ODI (USA)", td_bold), Paragraph("Needs fast, verifiable answers backed by federal IDs.", td_style),
         Paragraph("Reaches 100.0% SQL and mixed accuracy. CMPLID/CAMPNO citation faithfulness is 100.0% across all 45 test cases.", td_style)],
    ]
    t3 = Table(org_data, colWidths=[125, 165, 214], repeatRows=1)
    t3.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t3)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully generated at: {output_path}")


def set_cell_background(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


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
    run_title = p_title.add_run("Progress Report 4: AutoRecall Copilot")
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
        "Program: MSc Data Science, University of Europe for Applied Sciences\n"
        "Reporting period: Sprint 4, 8 to 21 December 2026"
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
        "Sprint 4 was my feature-freeze sprint. I had to fix the bugs I logged at the end of Sprint 3, which were Q30 and a pair of "
        "recall-ranking problems (Q38 and Q40). I also had to add automated tests, update README.md and run the final 45-question evaluation "
        "before locking the code for my January report and demo.\n\n"
        "When I went back into src/agent/agent_router.py, both root causes were easy to trace. For Q30, DuckDB already returned both numbers "
        "for KTM (285 complaints and 18 recalls). The problem was the answer template, which looked for an exact phrase. I changed it to check "
        "whether a recall query also asks for complaints.\n\n"
        "For Q38 and Q40, ORDER BY CAMPNO DESC LIMIT 8 let 2024 and 2025 campaigns push older landmark recalls past the top 8 rows. These were "
        "20V332000 (Ford F-150) and 15V568000 / 17V226000 (Hyundai Sonata/Santa Fe). I replaced the ordering with a small SQL relevance score "
        "that checks COMPNAME matches, defect keyword hits, model-year / recall-year overlap and campaign breadth. All three campaigns came back "
        "into the top results, and I did not hardcode any question IDs.\n\n"
        "I then added 8 pytest checks in tests/test_agent_router.py, and all 8 pass in 5.49 seconds. After that I re-ran "
        "eval/evaluate_models.py on all 45 questions. Agentic RAG went from 95.4% to 98.3% overall. It scored 100.0% on the 15 SQL questions "
        "and on the 15 mixed questions, where it is 60.0 percentage points ahead of Basic RAG (40.0%). Exact count accuracy was 100.0% across "
        "all 30 quantitative checks, with 100.0% verified CMPLID and CAMPNO citations.\n\n"
        "I skipped the optional topic clustering. This keeps the must-have pipeline stable at feature freeze, as I planned in my proposal."
    )

    add_sec("2. Project overview")
    doc.add_paragraph(
        "AutoRecall Copilot helps quality and safety engineers search NHTSA data from 2015 to 2025 with plain English questions. The data has "
        "1,006,636 consumer complaints and 209,408 recall entries. Every number and record ID is checked directly against the official federal "
        "tables (autorecall.duckdb).\n\n"
        "The final benchmark runs the same 45 questions (eval/benchmark_45q.json) on each setup. The first is a Plain LLM, a zero-shot parametric "
        "baseline with no database or vector lookup. Basic RAG uses single-path ChromaDB top-5 semantic search, without SQL tools or vehicle-type filtering.\n\n"
        "The last is Agentic RAG (v1.0 Feature Freeze). It routes each query to DuckDB SQL or domain-gated ChromaDB, and to both when needed. "
        "It ranks recalls by component and year relevance. Before replying, it checks every cited CMPLID and CAMPNO against DuckDB."
    )

    add_sec("3. Sprint 4 plan vs. actual progress")
    add_styled_table(doc, ["Planned task", "Status", "Notes"], [
        ("Fix Sprint 3 bugs (Q30, Q38, Q40)", "Done", "Fixed compound-count synthesis (Q30). Replaced CAMPNO DESC with SQL ranking on component and keyword matches plus year overlap (Q38, Q40) in src/agent/agent_router.py."),
        ("Write automated pytest tests", "Done", "Added 8 unit and integration tests in tests/test_agent_router.py. They cover routing, word-boundary parsing, clause scoping, SQL counts, recall ranking and fake-ID rejection (8 passed in 5.49s)."),
        ("Run final 3-way evaluation", "Done", "Re-ran eval/evaluate_models.py on all 45 questions and saved the new numbers to eval/evaluation_results_3way.json."),
        ("Update README.md and freeze features", "Done", "Updated README.md with verified dataset totals, test steps, a repo map and the final Sprint 4 benchmark table. Locked core features for report writing."),
        ("Optional topic grouping", "Skipped", "Dropped under the proposal's scope rules to keep the feature freeze clean before the 4 January final report."),
    ])

    add_sec("4. Final evaluation results and error fixes")
    doc.add_paragraph("Three-way comparison at feature freeze (eval/evaluate_models.py, 45 questions):")
    add_styled_table(doc, ["Metric", "Plain LLM", "Basic RAG (Top-5)", "Agentic RAG (v1.0)"], [
        ("Overall correctness (45Q)", "26.7%", "41.7%", "98.3%"),
        ("Text questions (15Q)", "55.0%", "85.0%", "95.0%"),
        ("SQL count questions (15Q)", "0.0%", "0.0%", "100.0%"),
        ("Mixed questions (15Q)", "25.0%", "40.0%", "100.0% (+60.0 pp)"),
        ("Motorcycle subset (18Q)", "26.7%", "41.7%", "98.3%"),
        ("Passenger car subset (27Q)", "26.7%", "41.7%", "98.3%"),
        ("Exact count accuracy", "0.0%", "0.0%", "100.0%"),
        ("Hit rate @ 5", "N/A", "97.8%", "100.0%"),
        ("Verified citations", "0.0%", "100.0%", "100.0%"),
        ("Average latency", "1.0 ms", "260.3 ms", "232.7 ms"),
    ])
    doc.add_paragraph(
        "All three issues flagged in Sprint 3 now pass at 100.0%.\n\n"
        "Q30 (KTM complaints and recalls) went from 0.0% to 100.0%. _synthesize_grounded_answer now prints "
        "complaint_count (285) and recall_campaign_count (18) whenever wants_recalls is set alongside complaints.\n\n"
        "Q38 (Ford F-150 master cylinder brake defect) went from 85.0% to 100.0%. Recalls are now scored by "
        "COMPNAME match, keyword hits (MASTER CYLINDER, BRAK), year overlap (2015-2020) and row count. This moved Campaign 20V332000 to #1, ahead of the 2025 campaigns.\n\n"
        "Q40 (Hyundai Sonata and Santa Fe engines) went from 85.0% to 100.0%. Grouping by CAMPNO and matching both model-year and launch-year (RCDATE) "
        "overlap brought up 17V226000 and 15V568000 alongside 20V746000.\n\n"
        "The remaining 1.7% gap comes from the 15 pure text questions, which score 0.95 each under the fixed rubric."
    )

    add_sec("5. Problems and edge cases solved")
    doc.add_paragraph(
        "Checking why Hyundai recalls 15V568000 and 17V226000 were missed showed me an NHTSA schema quirk I had not noticed before. "
        "The recalls were announced in 2015 and 2017 (RCDATE = 20150910 and 20170331), and they come up constantly in owner complaints from 2015 to 2019. "
        "Their YEARTXT rows, however, list MY 2011-2014 vehicles. A strict filter on YEARTXT BETWEEN 2015 AND 2019 would have removed both campaigns. "
        "Scoring either model-year overlap or announcement-year overlap solved this across the mixed queries (15/15 recall matches).\n\n"
        "I also noticed that README.md still had two draft numbers from Sprint 1, from before the full NHTSA load: 650,000+ complaints and a 1.40% motorcycle recall share. "
        "I checked autorecall.duckdb again. It has 5,591 motorcycle complaints and 1,001,045 car complaints. Motorcycles make up 2,805 of the 209,408 recall rows (1.34%). "
        "I updated README.md so every number matches the database."
    )

    add_sec("6. Next steps: final report and presentation (22 December 2026 to 18 January 2027)")
    doc.add_paragraph(
        "Write the final report (due 4 January 2027). I will export the final 3-way evaluation tables, per-category breakdowns, the Sprint 3 to 4 error analysis "
        "and system architecture diagrams into the capstone report.\n\n"
        "Record the presentation and elevator pitch (due 18 January 2027). I will build the slide deck and record a 15 to 20 minute on-camera presentation "
        "with a live walkthrough of 5 safety questions in Streamlit (src/app/streamlit_app.py). I will also record an elevator pitch video of up to 2 minutes, "
        "then upload everything with viewer access for humera.noor@gmail.com."
    )

    add_sec("7. Five organisations that need this")
    add_styled_table(doc, ["Organisation", "Why it matters to them", "How Sprint 4 helps"], [
        ("BMW Group (Munich)", "Manages car and motorcycle complaints under the same brand name.", "Automated pytest checks now lock in motorcycle domain gating and word-boundary regex parsing, so model filters stay intact."),
        ("KTM AG (Mattighofen)", "Tracks smaller powersports complaint volumes alongside recalls.", "The Q30 fix prints total filings (285) and distinct recall campaigns (18) in one SQL pass (~233 ms)."),
        ("Ford Motor Company", "Runs dozens of newer recall campaigns alongside older large-volume recalls.", "Relevance ranking now puts landmark defect campaigns (20V332000 master cylinder) first, above the 2025 alerts."),
        ("Hyundai Motor Group", "Faces multi-year engine defect trails across older and newer model years.", "Matching both YEARTXT and RCDATE years recovers 15V568000 and 17V226000 alongside 20V746000."),
        ("NHTSA ODI (USA)", "Needs fast, verifiable answers backed by federal IDs.", "Reaches 100.0% SQL and mixed accuracy. CMPLID/CAMPNO citation faithfulness is 100.0% across all 45 test cases."),
    ])

    doc.save(output_path)
    print(f"DOCX successfully generated at: {output_path}")


if __name__ == "__main__":
    workspace_pdf = r'c:\Users\Mohammed Zain\Capstone Project\Progress_Report_4_AutoRecall_Copilot.pdf'
    workspace_docx = r'c:\Users\Mohammed Zain\Capstone Project\Progress_Report_4_AutoRecall_Copilot.docx'
    sem3_pdf = r'd:\Germany\MSc Data Science\Sem 3\Progress_Report_4_AutoRecall_Copilot.pdf'
    sem3_docx = r'd:\Germany\MSc Data Science\Sem 3\Progress_Report_4_AutoRecall_Copilot.docx'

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

    safe_copy(workspace_pdf, os.path.join(downloads_dir, 'Progress_Report_4_AutoRecall_Copilot.pdf'))
    safe_copy(workspace_docx, os.path.join(downloads_dir, 'Progress_Report_4_AutoRecall_Copilot.docx'))

    if os.path.exists(desktop_dir):
        safe_copy(workspace_pdf, os.path.join(desktop_dir, 'Progress_Report_4_AutoRecall_Copilot.pdf'))
        safe_copy(workspace_docx, os.path.join(desktop_dir, 'Progress_Report_4_AutoRecall_Copilot.docx'))

    print("Progress Report 4 (v2 text) generation and sync complete!")
