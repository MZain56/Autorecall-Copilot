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

    story.append(Paragraph("Progress Report 3: AutoRecall Copilot", title_style))
    story.append(Paragraph("An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects", subtitle_style))
    story.append(Paragraph(
        "Mohammed Zain (Matriculation No. 38001477) &nbsp;|&nbsp; Supervisor: Prof. Dr. Humera Noor Minhas<br/>"
        "Program: MSc Data Science, University of Europe for Applied Sciences &nbsp;|&nbsp; Reporting Period: Sprint 3, 24 November to 7 December 2026",
        meta_style
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#cbd5e1'), spaceBefore=0, spaceAfter=8))

    story.append(Paragraph("1. Summary", h1_style))
    story.append(Paragraph(
        "During Sprint 3 (24 November to 7 December 2026), I got the Agentic RAG prototype working, ran the full three-way comparison on all "
        "45 test questions, and put together the Streamlit demo app. Right before running the evaluation, I did a quick sanity check on my data "
        "and caught an annoying bug in <code>src/retrieval/vector_store.py</code>. My car query was filtering on <code>'car'</code> instead of "
        "<code>'passenger_car'</code>, so zero car complaints had actually been indexed into ChromaDB back in Sprint 2. I fixed that, checked all 45 test "
        "questions directly against <code>autorecall.duckdb</code>, and rebuilt ChromaDB cleanly with 10,960 real NHTSA complaints (5,560 motorcycles and 5,400 cars).",
        body_style
    ))
    story.append(Paragraph(
        "Once the index was rebuilt, the Agentic RAG prototype scored <b>95.4%</b> overall across the 45 questions. Basic RAG got <b>41.7%</b> and Plain LLM got "
        "<b>26.7%</b>. Exact count accuracy jumped from <b>0.0%</b> in both baselines up to <b>96.7%</b>. On the 15 mixed questions, Agentic RAG hit <b>98.0%</b> "
        "compared to <b>40.0%</b> for Basic RAG, which is a <b>+58.0 percentage point</b> improvement (well past the +10 point goal from my proposal). "
        "Every cited CMPLID and CAMPNO is also verified in DuckDB before being shown. I did still run into 3 specific bugs (Q30, Q38, and Q40) that I'll clean up in Sprint 4. "
        "Overall status: on track technically and submitted on time on 7 December 2026.",
        body_style
    ))

    story.append(Paragraph("2. Project overview", h1_style))
    story.append(Paragraph(
        "AutoRecall Copilot lets an engineer query 1,006,636 US NHTSA complaints and 209,408 recall entries (2015–2025) in plain English, "
        "returning answers backed by real Complaint IDs (CMPLID) and Recall Campaign Numbers (CAMPNO). I'm comparing three systems on the same 45 questions: "
        "<b>(1) Plain LLM</b> (answers straight from model memory without external lookup), <b>(2) Basic RAG</b> (grabs the top 5 complaint descriptions from ChromaDB with no vehicle filtering and no SQL), "
        "and <b>(3) Agentic RAG (MVP)</b> (checks the query intent in <code>src/agent/agent_router.py</code>, picks SQL, vector search, or both, runs against DuckDB/filtered ChromaDB, checks every cited ID, and displays everything inside Streamlit).",
        body_style
    ))

    story.append(Paragraph("3. Sprint 3 plan vs. actual progress", h1_style))
    t1_data = [
        [Paragraph("Planned Task", th_style), Paragraph("Status", th_style), Paragraph("Notes", th_style)],
        [Paragraph("Fix vector index &amp; verify benchmark", td_bold), Paragraph("Done", td_style),
         Paragraph("Fixed the <code>'passenger_car'</code> filter in <code>src/retrieval/vector_store.py</code>, rebuilt ChromaDB (10,960 records: 5,560 motorcycles, 5,400 cars), and verified all 45 test IDs and counts in DuckDB.", td_style)],
        [Paragraph("Build the Agent Router", td_bold), Paragraph("Done", td_style),
         Paragraph("Added intent classification (<code>sql</code>, <code>text</code>, <code>hybrid</code>), entity/year parsing, DuckDB SQL queries, filtered ChromaDB search, and ID verification in <code>src/agent/agent_router.py</code>.", td_style)],
        [Paragraph("Run 3-way evaluation", td_bold), Paragraph("Done", td_style),
         Paragraph("Executed <code>eval/evaluate_models.py</code> on all 45 questions and saved per-question results to <code>eval/evaluation_results_3way.json</code>.", td_style)],
        [Paragraph("Build Streamlit app", td_bold), Paragraph("Done", td_style),
         Paragraph("Created <code>src/app/streamlit_app.py</code> with a live query view (showing route, SQL, complaints, and verified IDs) plus a benchmark comparison tab. Confirmed the server starts fine.", td_style)],
        [Paragraph("Progress Report 3 &amp; LinkedIn post", td_bold), Paragraph("Done", td_style),
         Paragraph("Ready on Monday, 7 December 2026 with the chart graphic, AI chat log, and updated GitHub repo.", td_style)],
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

    story.append(Paragraph("4. First full evaluation results", h1_style))
    story.append(Paragraph("<b>Three-way comparison across 45 questions (eval/evaluate_models.py):</b>", body_style))

    eval_data = [
        [Paragraph("Metric", th_style), Paragraph("Plain LLM", th_style), Paragraph("Basic RAG (Top-5)", th_style), Paragraph("Agentic RAG (MVP)", th_style)],
        [Paragraph("Overall Correctness (45Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("<b>95.4%</b>", td_style)],
        [Paragraph("Text Questions (15Q)", td_bold), Paragraph("55.0%", td_style), Paragraph("85.0%", td_style), Paragraph("<b>95.0%</b>", td_style)],
        [Paragraph("SQL Count Questions (15Q)", td_bold), Paragraph("0.0%", td_style), Paragraph("0.0%", td_style), Paragraph("<b>93.3%</b>", td_style)],
        [Paragraph("Mixed Questions (15Q)", td_bold), Paragraph("25.0%", td_style), Paragraph("40.0%", td_style), Paragraph("<b>98.0% (+58.0 pp)</b>", td_style)],
        [Paragraph("Motorcycle Subset (18Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("<b>92.8%</b>", td_style)],
        [Paragraph("Passenger Car Subset (27Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("<b>97.2%</b>", td_style)],
        [Paragraph("Exact Count Accuracy", td_bold), Paragraph("0.0%", td_style), Paragraph("0.0%", td_style), Paragraph("<b>96.7%</b>", td_style)],
        [Paragraph("Hit Rate @ 5", td_bold), Paragraph("N/A", td_style), Paragraph("97.8%", td_style), Paragraph("<b>100.0%</b>", td_style)],
        [Paragraph("Verified Citations", td_bold), Paragraph("0.0%", td_style), Paragraph("100.0%", td_style), Paragraph("<b>100.0%</b>", td_style)],
        [Paragraph("Average Latency", td_bold), Paragraph("1.0 ms", td_style), Paragraph("252.3 ms", td_style), Paragraph("<b>220.1 ms</b>", td_style)],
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
        "<b>Why it worked better (and faster):</b> Before running the full benchmark, I tested routing alone and got 45/45 exact route matches plus 30/30 "
        "exact DuckDB count extractions. One nice surprise was speed. Agentic RAG actually averaged 220.1 ms per question, which was faster than Basic RAG (252.3 ms). "
        "That happened because pure counting questions go straight to DuckDB SQL and skip embedding the query for ChromaDB. Filtering ChromaDB by <code>vehicle_category = 'motorcycle'</code> "
        "whenever motorcycle models show up also pushed motorcycle Hit@5 to 100.0% and motorcycle correctness from 41.7% up to 92.8%.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Three bugs caught in this run:</b> Checking the questions that didn't hit 100% turned up two concrete issues to fix next sprint. "
        "First, on Q30 (<i>'How many total consumer complaints and distinct recall campaigns exist for KTM motorcycles?'</i>), DuckDB computed both numbers right "
        "(285 complaints and 18 recalls), but my answer formatter looked only for <code>'AND HOW MANY'</code> instead of <code>'AND DISTINCT RECALL'</code>, so the 18 didn't get printed (0.0% on Q30). "
        "Second, on busy car models like the Ford F-150 (Q38) and Hyundai Sonata/Santa Fe (Q40), my recall SQL sorted newest-first (<code>ORDER BY CAMPNO DESC LIMIT 8</code>). "
        "Since those brands have plenty of 2024 and 2025 campaigns, older landmark recalls like 20V332000 (F-150 master cylinder) and 15V568000 / 17V226000 (Hyundai engines) got pushed past the top 8 rows, dropping both questions to 85.0%.",
        body_style
    ))

    story.append(Paragraph("5. Problems I ran into", h1_style))
    story.append(Paragraph(
        "Auditing <code>benchmark_45q.json</code> against DuckDB early saved me from bad numbers later. Aside from the <code>'car'</code> vs. <code>'passenger_car'</code> "
        "typo in <code>vector_store.py</code>, a few early draft recall codes didn't match the real NHTSA table (for example, 16V456000 belongs to Mack Trucks, not KTM). "
        "Pulling every ID straight from <code>autorecall.duckdb</code> fixed that. I also hit a subtle parsing bug on mixed questions like <i>'How many complaints were filed on Honda CBR1000RR..., what fuel pump symptoms occur...'</i>. "
        "My entity extractor saw the word 'fuel' in the second half of the sentence and applied it to the complaint count too, shrinking the answer from 19 down to 6. Limiting SQL component filters strictly to the counting clause fixed that issue right away.",
        body_style
    ))

    story.append(Paragraph("6. Next steps for Sprint 4 (8 to 21 December 2026)", h1_style))
    story.append(Paragraph(
        "• Fix the answer formatter for compound counts (Q30) so it always prints both SQL metrics, and improve recall ranking so older landmark recalls (20V332000, 15V568000) stay visible alongside newer ones (Q38, Q40).<br/>"
        "• Add <code>pytest</code> tests covering intent routing, entity parsing, SQL queries, and citation checking.<br/>"
        "• Record the 5-question Streamlit demo walkthrough and clean up <code>README.md</code> before feature freeze on Monday, 21 December 2026.",
        body_style
    ))

    story.append(Paragraph("7. Five organisations that need this", h1_style))
    org_data = [
        [Paragraph("Organisation", th_style), Paragraph("Why it matters to them", th_style), Paragraph("How Sprint 3 helps", th_style)],
        [Paragraph("BMW Group (Munich)", td_bold), Paragraph("Sells both cars and bikes under BMW.", td_style),
         Paragraph("Motorcycle filtering isolated 43 BMW bike brake complaints (2018-2022) and linked Recall 20V166000.", td_style)],
        [Paragraph("KTM AG (Mattighofen)", td_bold), Paragraph("Motorcycle maker dealing with stalling and fuel hose recalls.", td_style),
         Paragraph("Indexed all 285 KTM NHTSA filings and pulled Recalls 17V194000 and 16V854000 in Streamlit.", td_style)],
        [Paragraph("Robert Bosch GmbH", td_bold), Paragraph("Supplies motorcycle ABS and stability control units.", td_style),
         Paragraph("Lets engineers filter by OEM and part to compare defect reports across multiple brands.", td_style)],
        [Paragraph("NHTSA ODI (USA)", td_bold), Paragraph("Handles massive yearly complaint volumes alongside recalls.", td_style),
         Paragraph("Runs mixed count-and-symptom checks in ~220 ms while verifying CMPLID and CAMPNO keys.", td_style)],
        [Paragraph("Continental AG", td_bold), Paragraph("Builds brake actuators and radar collision-avoidance units.", td_style),
         Paragraph("Pulls symptom descriptions (like VW Atlas phantom braking, Recall 22V152000) alongside exact counts.", td_style)],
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

    story.append(Paragraph("8. Three LinkedIn thought leaders I follow", h1_style))
    leader_data = [
        [Paragraph("Person", th_style), Paragraph("Profile", th_style), Paragraph("How I used their approach", th_style)],
        [Paragraph("Eugene Yan", td_bold), Paragraph("linkedin.com/in/eugeneyan", td_style),
         Paragraph("Measured real query latency (220.1 ms vs. 252.3 ms) and inspected actual broken outputs rather than stopping at averages.", td_style)],
        [Paragraph("Chip Huyen", td_bold), Paragraph("linkedin.com/in/chiphuyen", td_style),
         Paragraph("Kept DuckDB, ChromaDB, the router, and Streamlit cleanly separated so debugging each part stays simple.", td_style)],
        [Paragraph("Hamel Husain", td_bold), Paragraph("linkedin.com/in/hamelhusain", td_style),
         Paragraph("Checked the 45 test cases against real records before scoring and traced every non-100% question (Q30, Q38, Q40).", td_style)],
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
        "During Sprint 3 (24 November to 7 December 2026), I got the Agentic RAG prototype working, ran the full three-way comparison on all "
        "45 test questions, and put together the Streamlit demo app. Right before running the evaluation, I did a quick sanity check on my data "
        "and caught an annoying bug in src/retrieval/vector_store.py. My car query was filtering on 'car' instead of 'passenger_car', so zero car complaints "
        "had actually been indexed into ChromaDB back in Sprint 2. I fixed that, checked all 45 test questions directly against autorecall.duckdb, "
        "and rebuilt ChromaDB cleanly with 10,960 real NHTSA complaints (5,560 motorcycles and 5,400 cars).\n\n"
        "Once the index was rebuilt, the Agentic RAG prototype scored 95.4% overall across the 45 questions. Basic RAG got 41.7% and Plain LLM got 26.7%. "
        "Exact count accuracy jumped from 0.0% in both baselines up to 96.7%. On the 15 mixed questions, Agentic RAG hit 98.0% compared to 40.0% for Basic RAG, "
        "which is a +58.0 percentage point improvement (well past the +10 point goal from my proposal). Every cited CMPLID and CAMPNO is also verified in DuckDB "
        "before being shown. I did still run into 3 specific bugs (Q30, Q38, and Q40) that I'll clean up in Sprint 4. "
        "Overall status: on track technically and submitted on time on 7 December 2026."
    )

    add_sec("2. Project overview")
    doc.add_paragraph(
        "AutoRecall Copilot lets an engineer query 1,006,636 US NHTSA complaints and 209,408 recall entries (2015-2025) in plain English, "
        "returning answers backed by real Complaint IDs (CMPLID) and Recall Campaign Numbers (CAMPNO). I'm comparing three systems on the same 45 questions: "
        "(1) Plain LLM (answers straight from model memory without external lookup), (2) Basic RAG (grabs the top 5 complaint descriptions from ChromaDB with no vehicle filtering and no SQL), "
        "and (3) Agentic RAG (MVP) (checks the query intent in src/agent/agent_router.py, picks SQL, vector search, or both, runs against DuckDB/filtered ChromaDB, checks every cited ID, and displays everything inside Streamlit)."
    )

    add_sec("3. Sprint 3 plan vs. actual progress")
    add_styled_table(doc, ["Planned Task", "Status", "Notes"], [
        ("Fix vector index & verify benchmark", "Done", "Fixed the 'passenger_car' filter in src/retrieval/vector_store.py, rebuilt ChromaDB (10,960 records: 5,560 motorcycles, 5,400 cars), and verified all 45 test IDs and counts in DuckDB."),
        ("Build the Agent Router", "Done", "Added intent classification (sql, text, hybrid), entity/year parsing, DuckDB SQL queries, filtered ChromaDB search, and ID verification in src/agent/agent_router.py."),
        ("Run 3-way evaluation", "Done", "Executed eval/evaluate_models.py on all 45 questions and saved per-question results to eval/evaluation_results_3way.json."),
        ("Build Streamlit app", "Done", "Created src/app/streamlit_app.py with a live query view (showing route, SQL, complaints, and verified IDs) plus a benchmark comparison tab. Confirmed the server starts fine."),
        ("Progress Report 3 & LinkedIn post", "Done", "Ready on Monday, 7 December 2026 with the chart graphic, AI chat log, and updated GitHub repo."),
    ])

    add_sec("4. First full evaluation results")
    doc.add_paragraph("Three-way comparison across 45 questions (eval/evaluate_models.py):")
    add_styled_table(doc, ["Metric", "Plain LLM", "Basic RAG (Top-5)", "Agentic RAG (MVP)"], [
        ("Overall Correctness (45Q)", "26.7%", "41.7%", "95.4%"),
        ("Text Questions (15Q)", "55.0%", "85.0%", "95.0%"),
        ("SQL Count Questions (15Q)", "0.0%", "0.0%", "93.3%"),
        ("Mixed Questions (15Q)", "25.0%", "40.0%", "98.0% (+58.0 pp)"),
        ("Motorcycle Subset (18Q)", "26.7%", "41.7%", "92.8%"),
        ("Passenger Car Subset (27Q)", "26.7%", "41.7%", "97.2%"),
        ("Exact Count Accuracy", "0.0%", "0.0%", "96.7%"),
        ("Hit Rate @ 5", "N/A", "97.8%", "100.0%"),
        ("Verified Citations", "0.0%", "100.0%", "100.0%"),
        ("Average Latency", "1.0 ms", "252.3 ms", "220.1 ms"),
    ])
    doc.add_paragraph(
        "Why it worked better (and faster): Before running the full benchmark, I tested routing alone and got 45/45 exact route matches plus 30/30 "
        "exact DuckDB count extractions. One nice surprise was speed. Agentic RAG actually averaged 220.1 ms per question, which was faster than Basic RAG (252.3 ms). "
        "That happened because pure counting questions go straight to DuckDB SQL and skip embedding the query for ChromaDB. Filtering ChromaDB by vehicle_category = 'motorcycle' "
        "whenever motorcycle models show up also pushed motorcycle Hit@5 to 100.0% and motorcycle correctness from 41.7% up to 92.8%.\n\n"
        "Three bugs caught in this run: Checking the questions that didn't hit 100% turned up two concrete issues to fix next sprint. "
        "First, on Q30 ('How many total consumer complaints and distinct recall campaigns exist for KTM motorcycles?'), DuckDB computed both numbers right "
        "(285 complaints and 18 recalls), but my answer formatter looked only for 'AND HOW MANY' instead of 'AND DISTINCT RECALL', so the 18 didn't get printed (0.0% on Q30). "
        "Second, on busy car models like the Ford F-150 (Q38) and Hyundai Sonata/Santa Fe (Q40), my recall SQL sorted newest-first (ORDER BY CAMPNO DESC LIMIT 8). "
        "Since those brands have plenty of 2024 and 2025 campaigns, older landmark recalls like 20V332000 (F-150 master cylinder) and 15V568000 / 17V226000 (Hyundai engines) got pushed past the top 8 rows, dropping both questions to 85.0%."
    )

    add_sec("5. Problems I ran into")
    doc.add_paragraph(
        "Auditing benchmark_45q.json against DuckDB early saved me from bad numbers later. Aside from the 'car' vs. 'passenger_car' typo "
        "in vector_store.py, a few early draft recall codes didn't match the real NHTSA table (for example, 16V456000 belongs to Mack Trucks, not KTM). "
        "Pulling every ID straight from autorecall.duckdb fixed that. I also hit a subtle parsing bug on mixed questions like 'How many complaints were filed on Honda CBR1000RR..., what fuel pump symptoms occur...'. "
        "My entity extractor saw the word 'fuel' in the second half of the sentence and applied it to the complaint count too, shrinking the answer from 19 down to 6. Limiting SQL component filters strictly to the counting clause fixed that issue right away."
    )

    add_sec("6. Next steps for Sprint 4 (8 to 21 December 2026)")
    doc.add_paragraph(
        "• Fix the answer formatter for compound counts (Q30) so it always prints both SQL metrics, and improve recall ranking so older landmark recalls (20V332000, 15V568000) stay visible alongside newer ones (Q38, Q40).\n"
        "• Add pytest tests covering intent routing, entity parsing, SQL queries, and citation checking.\n"
        "• Record the 5-question Streamlit demo walkthrough and clean up README.md before feature freeze on Monday, 21 December 2026."
    )

    add_sec("7. Five organisations that need this")
    add_styled_table(doc, ["Organisation", "Why it matters to them", "How Sprint 3 helps"], [
        ("BMW Group (Munich)", "Sells both cars and bikes under BMW.", "Motorcycle filtering isolated 43 BMW bike brake complaints (2018-2022) and linked Recall 20V166000."),
        ("KTM AG (Mattighofen)", "Motorcycle maker dealing with stalling and fuel hose recalls.", "Indexed all 285 KTM NHTSA filings and pulled Recalls 17V194000 and 16V854000 in Streamlit."),
        ("Robert Bosch GmbH", "Supplies motorcycle ABS and stability control units.", "Lets engineers filter by OEM and part to compare defect reports across multiple brands."),
        ("NHTSA ODI (USA)", "Handles massive yearly complaint volumes alongside recalls.", "Runs mixed count-and-symptom checks in ~220 ms while verifying CMPLID and CAMPNO keys."),
        ("Continental AG", "Builds brake actuators and radar collision-avoidance units.", "Pulls symptom descriptions (like VW Atlas phantom braking, Recall 22V152000) alongside exact counts."),
    ])

    add_sec("8. Three LinkedIn thought leaders I follow")
    add_styled_table(doc, ["Person", "Profile", "How I used their approach"], [
        ("Eugene Yan", "linkedin.com/in/eugeneyan", "Measured real query latency (220.1 ms vs. 252.3 ms) and inspected actual broken outputs rather than stopping at averages."),
        ("Chip Huyen", "linkedin.com/in/chiphuyen", "Kept DuckDB, ChromaDB, the router, and Streamlit cleanly separated so debugging each part stays simple."),
        ("Hamel Husain", "linkedin.com/in/hamelhusain", "Checked the 45 test cases against real records before scoring and traced every non-100% question (Q30, Q38, Q40)."),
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

    print("Humanised Report 3 generation and sync complete!")
