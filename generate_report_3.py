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
        "In Sprint 3 (24 November to 7 December 2026), I built the working Agentic RAG system, ran the first full three-way comparison across all "
        "45 test questions, and put together the Streamlit demo app. While checking my files before running the full evaluation, I spotted a bug in "
        "<code>src/retrieval/vector_store.py</code> where the car query checked for <code>'car'</code> instead of <code>'passenger_car'</code>, which meant zero "
        "passenger car complaints had been added to ChromaDB in Sprint 2. I fixed that, verified all 45 benchmark questions directly against "
        "<code>autorecall.duckdb</code>, and rebuilt the ChromaDB index with 10,960 real NHTSA complaints (5,560 motorcycles and 5,400 cars).",
        body_style
    ))
    story.append(Paragraph(
        "With everything cleaned up, the Agentic RAG MVP scored <b>95.4%</b> overall across the 45 questions, compared to <b>41.7%</b> for Basic RAG "
        "and <b>26.7%</b> for Plain LLM. Exact count accuracy went from <b>0.0%</b> in both baselines to <b>96.7%</b>. On mixed questions—where the system "
        "has to count complaints, explain symptoms, and look up recalls—Agentic RAG reached <b>98.0%</b> versus <b>40.0%</b> for Basic RAG "
        "(<b>+58.0 percentage points</b>, well above the +10 point goal in my proposal). Every cited CMPLID and CAMPNO is checked against DuckDB before "
        "the answer is printed. I also caught 3 specific bugs in this run (Q30, Q38, and Q40) that I will fix in Sprint 4. "
        "<b>Overall status:</b> On track and submitted on time on 7 December 2026.",
        body_style
    ))

    story.append(Paragraph("2. The project in brief", h1_style))
    story.append(Paragraph(
        "AutoRecall Copilot lets an engineer ask plain-English questions over 1,006,636 official US NHTSA complaints and 209,408 recall entries from 2015–2025, "
        "and gives back answers with real Complaint IDs (CMPLID) and Recall Campaign Numbers (CAMPNO). I am testing three setups on the exact same 45 questions: "
        "<b>(1) Plain LLM</b> (model memory with no files), <b>(2) Basic RAG</b> (top 5 ChromaDB results without vehicle filtering or SQL), and "
        "<b>(3) Agentic RAG (MVP)</b> (<code>src/agent/agent_router.py</code> picking SQL, vector search, or both, verifying IDs in DuckDB, and displaying results in Streamlit).",
        body_style
    ))

    story.append(Paragraph("3. Status against the project plan", h1_style))
    t1_data = [
        [Paragraph("Planned in Sprint 3", th_style), Paragraph("Status", th_style), Paragraph("Details", th_style)],
        [Paragraph("Fix vector index &amp; audit benchmark", td_bold), Paragraph("Done", td_style),
         Paragraph("Fixed the <code>'passenger_car'</code> filter bug in <code>src/retrieval/vector_store.py</code>, rebuilt ChromaDB with 10,960 real complaints (5,560 motorcycles, 5,400 cars), and verified all 45 test IDs and SQL counts in DuckDB.", td_style)],
        [Paragraph("Build the Agent Router &amp; tools", td_bold), Paragraph("Done", td_style),
         Paragraph("Wrote <code>src/agent/agent_router.py</code> with intent routing (<code>sql</code>, <code>text</code>, <code>hybrid</code>), entity/year parsing, DuckDB SQL queries, vehicle-filtered ChromaDB search, and citation checking.", td_style)],
        [Paragraph("First full 3-way evaluation", td_bold), Paragraph("Done", td_style),
         Paragraph("Ran <code>eval/evaluate_models.py</code> across all 45 questions and saved the full per-question results to <code>eval/evaluation_results_3way.json</code>.", td_style)],
        [Paragraph("Build the Streamlit app", td_bold), Paragraph("Done", td_style),
         Paragraph("Built <code>src/app/streamlit_app.py</code> with a live question tab (showing route, SQL, retrieved complaints, and verified IDs) and a benchmark comparison tab. Tested that the server starts cleanly.", td_style)],
        [Paragraph("Progress Report 3 &amp; LinkedIn post", td_bold), Paragraph("Done on time", td_style),
         Paragraph("Submitted on Monday, 7 December 2026 along with the Sprint 3 chart graphic, AI chat log, and updated GitHub repository.", td_style)],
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

    story.append(Paragraph("4. What the first 3-way evaluation showed", h1_style))
    story.append(Paragraph("<b>Results across all 45 questions (from eval/evaluate_models.py):</b>", body_style))

    eval_data = [
        [Paragraph("Metric", th_style), Paragraph("Plain LLM", th_style), Paragraph("Basic RAG (Top-5)", th_style), Paragraph("Agentic RAG (MVP)", th_style)],
        [Paragraph("Overall Correctness (45Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("<b>95.4%</b>", td_style)],
        [Paragraph("Text Questions (15Q)", td_bold), Paragraph("55.0%", td_style), Paragraph("85.0%", td_style), Paragraph("<b>95.0%</b>", td_style)],
        [Paragraph("SQL Count Questions (15Q)", td_bold), Paragraph("0.0%", td_style), Paragraph("0.0%", td_style), Paragraph("<b>93.3%</b>", td_style)],
        [Paragraph("Mixed Questions (15Q)", td_bold), Paragraph("25.0%", td_style), Paragraph("40.0%", td_style), Paragraph("<b>98.0% (+58.0 pp)</b>", td_style)],
        [Paragraph("Motorcycle Questions (18Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("<b>92.8%</b>", td_style)],
        [Paragraph("Passenger Car Questions (27Q)", td_bold), Paragraph("26.7%", td_style), Paragraph("41.7%", td_style), Paragraph("<b>97.2%</b>", td_style)],
        [Paragraph("Exact Count Accuracy", td_bold), Paragraph("0.0%", td_style), Paragraph("0.0%", td_style), Paragraph("<b>96.7%</b>", td_style)],
        [Paragraph("Retrieval Hit Rate @ 5", td_bold), Paragraph("N/A", td_style), Paragraph("97.8%", td_style), Paragraph("<b>100.0%</b>", td_style)],
        [Paragraph("Verified Citation Faithfulness", td_bold), Paragraph("0.0%", td_style), Paragraph("100.0%", td_style), Paragraph("<b>100.0%</b>", td_style)],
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
        "<b>Why the agent beat both baselines:</b> All 45 questions were routed cleanly before scoring (15 text, 15 sql, 15 hybrid) and all 30 counting queries "
        "pulled the exact matching count in DuckDB pre-checks. Agentic RAG actually ran faster on average (220.1 ms) than Basic RAG (252.3 ms), because pure counting "
        "questions skip vector embedding and run straight in DuckDB. Detecting motorcycle models and filtering ChromaDB by <code>vehicle_category = 'motorcycle'</code> "
        "pushed motorcycle retrieval Hit@5 to 100.0% and motorcycle correctness from 41.7% to 92.8%.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Three bugs I found in this first run:</b> On Q30 (<i>'How many total consumer complaints and distinct recall campaigns exist for KTM motorcycles?'</i>), "
        "SQL returned both 285 complaints and 18 recalls, so the database step worked fine. However, my answer formatter only looked for the phrase <code>'AND HOW MANY'</code> "
        "and skipped printing the 18 recalls in the text reply, giving 0.0% on Q30. On Q38 (Ford F-150 brake master cylinder) and Q40 (Hyundai Sonata/Santa Fe engine wear), "
        "my recall SQL sorted strictly newest-first (<code>ORDER BY CAMPNO DESC LIMIT 8</code>). Because Ford and Hyundai have lots of 2024–2025 recalls, older well-known campaigns "
        "like <code>20V332000</code>, <code>15V568000</code>, and <code>17V226000</code> got cut off past the top 8 rows, dropping both questions to 85.0%.",
        body_style
    ))

    story.append(Paragraph("5. Problems I ran into and what I learned", h1_style))
    story.append(Paragraph(
        "Auditing <code>benchmark_45q.json</code> against DuckDB caught the <code>'car'</code> vs. <code>'passenger_car'</code> mismatch in <code>vector_store.py</code> as well "
        "as a couple of wrong recall codes from earlier notes (for example, <code>16V456000</code> actually belonged to Mack Trucks, not KTM). Rebuilding the benchmark from "
        "DuckDB queries fixed that cleanly. Also, on multi-part mixed questions like <i>'How many complaints were filed on Honda CBR1000RR..., what fuel pump symptoms occur...'</i>, "
        "my parser initially picked up 'fuel' from the second half of the sentence and filtered the complaint count down from 19 to 6. Restricting component filters only to the counting "
        "clause fixed that right away. Running the full 45-question test early is worth the effort even when scores aren't 100%, because it shows exact formatting and ranking bugs (Q30, Q38, Q40) before the project freezes.",
        body_style
    ))

    story.append(Paragraph("6. Next steps (Sprint 4: 8 to 21 December 2026)", h1_style))
    story.append(Paragraph(
        "• Fix the answer formatter bug on Q30 so compound counts always print both numbers, and adjust recall sorting so older relevant campaigns (20V332000, 15V568000) are not pushed out by newer 2025 recalls on Q38 and Q40.<br/>"
        "• Write automated <code>pytest</code> checks for routing, entity parsing, SQL queries, and citation checking.<br/>"
        "• Record a quick 5-question walkthrough of the Streamlit app and clean up <code>README.md</code> before feature freeze on Monday, 21 December 2026.",
        body_style
    ))

    story.append(Paragraph("7. Five organisations that need this use case", h1_style))
    org_data = [
        [Paragraph("Organisation", th_style), Paragraph("Why it matters to them", th_style), Paragraph("How the Sprint 3 MVP helps", th_style)],
        [Paragraph("BMW Group (Munich)", td_bold), Paragraph("Builds both cars and motorcycles under the BMW make.", td_style),
         Paragraph("Motorcycle filtering isolated 43 BMW bike brake complaints (2018–2022) and pulled Recall 20V166000.", td_style)],
        [Paragraph("KTM AG (Mattighofen)", td_bold), Paragraph("Motorcycle manufacturer dealing with engine stalling and fuel hose recalls.", td_style),
         Paragraph("Indexed all 285 KTM NHTSA complaints and linked Recalls 17V194000 and 16V854000 inside Streamlit.", td_style)],
        [Paragraph("Robert Bosch GmbH", td_bold), Paragraph("Supplies motorcycle ABS hardware and stability control sensors.", td_style),
         Paragraph("Lets engineers filter by OEM and component to check whether issues repeat across multiple bike brands.", td_style)],
        [Paragraph("NHTSA ODI (USA)", td_bold), Paragraph("Reviews tens of thousands of complaints each year alongside recall files.", td_style),
         Paragraph("Answers mixed count-and-symptom queries in ~220 ms while verifying CMPLID and CAMPNO numbers.", td_style)],
        [Paragraph("Continental AG", td_bold), Paragraph("Supplies brake actuators and collision-avoidance radar units.", td_style),
         Paragraph("Pulls symptom descriptions like phantom AEB braking (VW Atlas Recall 22V152000) next to exact counts.", td_style)],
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
        [Paragraph("Person", th_style), Paragraph("Profile", th_style), Paragraph("How I used their approach in Sprint 3", th_style)],
        [Paragraph("Eugene Yan", td_bold), Paragraph("linkedin.com/in/eugeneyan", td_style),
         Paragraph("Tracked real latency (220.1 ms vs. 252.3 ms), looked at individual errors instead of just averages, and kept the pipeline simple.", td_style)],
        [Paragraph("Chip Huyen", td_bold), Paragraph("linkedin.com/in/chiphuyen", td_style),
         Paragraph("Kept the SQL store, vector index, router, and Streamlit frontend separated cleanly so each piece is easy to debug.", td_style)],
        [Paragraph("Hamel Husain", td_bold), Paragraph("linkedin.com/in/hamelhusain", td_style),
         Paragraph("Audited the test questions against ground-truth data before trusting metrics and did proper error analysis on Q30, Q38, and Q40.", td_style)],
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
        "In Sprint 3 (24 November to 7 December 2026), I built the working Agentic RAG system, ran the first full three-way comparison across all "
        "45 test questions, and put together the Streamlit demo app. While checking my files before running the full evaluation, I spotted a bug in "
        "src/retrieval/vector_store.py where the car query checked for 'car' instead of 'passenger_car', which meant zero passenger car complaints had been "
        "added to ChromaDB in Sprint 2. I fixed that, verified all 45 benchmark questions directly against autorecall.duckdb, and rebuilt the ChromaDB index "
        "with 10,960 real NHTSA complaints (5,560 motorcycles and 5,400 cars).\n\n"
        "With everything cleaned up, the Agentic RAG MVP scored 95.4% overall across the 45 questions, compared to 41.7% for Basic RAG and 26.7% for Plain LLM. "
        "Exact count accuracy went from 0.0% in both baselines to 96.7%. On mixed questions—where the system has to count complaints, explain symptoms, and look up recalls—"
        "Agentic RAG reached 98.0% versus 40.0% for Basic RAG (+58.0 percentage points, well above the +10 point goal in my proposal). Every cited CMPLID and CAMPNO is checked "
        "against DuckDB before the answer is printed. I also caught 3 specific bugs in this run (Q30, Q38, and Q40) that I will fix in Sprint 4. "
        "Overall status: On track and submitted on time on 7 December 2026."
    )

    add_sec("2. The project in brief")
    doc.add_paragraph(
        "AutoRecall Copilot lets an engineer ask plain-English questions over 1,006,636 official US NHTSA complaints and 209,408 recall entries from 2015–2025, "
        "and gives back answers with real Complaint IDs (CMPLID) and Recall Campaign Numbers (CAMPNO). I am testing three setups on the exact same 45 questions: "
        "(1) Plain LLM (model memory with no files), (2) Basic RAG (top 5 ChromaDB results without vehicle filtering or SQL), and "
        "(3) Agentic RAG (MVP) (src/agent/agent_router.py picking SQL, vector search, or both, verifying IDs in DuckDB, and displaying results in Streamlit)."
    )

    add_sec("3. Status against the project plan")
    add_styled_table(doc, ["Planned in Sprint 3", "Status", "Details"], [
        ("Fix vector index & audit benchmark", "Done", "Fixed the 'passenger_car' filter bug in src/retrieval/vector_store.py, rebuilt ChromaDB with 10,960 real complaints (5,560 motorcycles, 5,400 cars), and verified all 45 test IDs and SQL counts in DuckDB."),
        ("Build the Agent Router & tools", "Done", "Wrote src/agent/agent_router.py with intent routing (sql, text, hybrid), entity/year parsing, DuckDB SQL queries, vehicle-filtered ChromaDB search, and citation checking."),
        ("First full 3-way evaluation", "Done", "Ran eval/evaluate_models.py across all 45 questions and saved the full per-question results to eval/evaluation_results_3way.json."),
        ("Build the Streamlit app", "Done", "Built src/app/streamlit_app.py with a live question tab (showing route, SQL, retrieved complaints, and verified IDs) and a benchmark comparison tab. Tested that the server starts cleanly."),
        ("Progress Report 3 & LinkedIn post", "Done on time", "Submitted on Monday, 7 December 2026 along with the Sprint 3 chart graphic, AI chat log, and updated GitHub repository."),
    ])

    add_sec("4. What the first 3-way evaluation showed")
    doc.add_paragraph("Results across all 45 questions (from eval/evaluate_models.py):")
    add_styled_table(doc, ["Metric", "Plain LLM", "Basic RAG (Top-5)", "Agentic RAG (MVP)"], [
        ("Overall Correctness (45Q)", "26.7%", "41.7%", "95.4%"),
        ("Text Questions (15Q)", "55.0%", "85.0%", "95.0%"),
        ("SQL Count Questions (15Q)", "0.0%", "0.0%", "93.3%"),
        ("Mixed Questions (15Q)", "25.0%", "40.0%", "98.0% (+58.0 pp)"),
        ("Motorcycle Questions (18Q)", "26.7%", "41.7%", "92.8%"),
        ("Passenger Car Questions (27Q)", "26.7%", "41.7%", "97.2%"),
        ("Exact Count Accuracy", "0.0%", "0.0%", "96.7%"),
        ("Retrieval Hit Rate @ 5", "N/A", "97.8%", "100.0%"),
        ("Verified Citation Faithfulness", "0.0%", "100.0%", "100.0%"),
        ("Average Latency", "1.0 ms", "252.3 ms", "220.1 ms"),
    ])
    doc.add_paragraph(
        "Why the agent beat both baselines: All 45 questions were routed cleanly before scoring (15 text, 15 sql, 15 hybrid) and all 30 counting queries "
        "pulled the exact matching count in DuckDB pre-checks. Agentic RAG actually ran faster on average (220.1 ms) than Basic RAG (252.3 ms), because pure counting "
        "questions skip vector embedding and run straight in DuckDB. Detecting motorcycle models and filtering ChromaDB by vehicle_category = 'motorcycle' "
        "pushed motorcycle retrieval Hit@5 to 100.0% and motorcycle correctness from 41.7% to 92.8%.\n\n"
        "Three bugs I found in this first run: On Q30 ('How many total consumer complaints and distinct recall campaigns exist for KTM motorcycles?'), "
        "SQL returned both 285 complaints and 18 recalls, so the database step worked fine. However, my answer formatter only looked for the phrase 'AND HOW MANY' "
        "and skipped printing the 18 recalls in the text reply, giving 0.0% on Q30. On Q38 (Ford F-150 brake master cylinder) and Q40 (Hyundai Sonata/Santa Fe engine wear), "
        "my recall SQL sorted strictly newest-first (ORDER BY CAMPNO DESC LIMIT 8). Because Ford and Hyundai have lots of 2024–2025 recalls, older well-known campaigns "
        "like 20V332000, 15V568000, and 17V226000 got cut off past the top 8 rows, dropping both questions to 85.0%."
    )

    add_sec("5. Problems I ran into and what I learned")
    doc.add_paragraph(
        "Auditing benchmark_45q.json against DuckDB caught the 'car' vs. 'passenger_car' mismatch in vector_store.py as well as a couple of wrong recall codes "
        "from earlier notes (for example, 16V456000 actually belonged to Mack Trucks, not KTM). Rebuilding the benchmark from DuckDB queries fixed that cleanly. "
        "Also, on multi-part mixed questions like 'How many complaints were filed on Honda CBR1000RR..., what fuel pump symptoms occur...', my parser initially picked up 'fuel' "
        "from the second half of the sentence and filtered the complaint count down from 19 to 6. Restricting component filters only to the counting clause fixed that right away. "
        "Running the full 45-question test early is worth the effort even when scores aren't 100%, because it shows exact formatting and ranking bugs (Q30, Q38, Q40) before the project freezes."
    )

    add_sec("6. Next steps (Sprint 4: 8 to 21 December 2026)")
    doc.add_paragraph(
        "• Fix the answer formatter bug on Q30 so compound counts always print both numbers, and adjust recall sorting so older relevant campaigns (20V332000, 15V568000) are not pushed out by newer 2025 recalls on Q38 and Q40.\n"
        "• Write automated pytest checks for routing, entity parsing, SQL queries, and citation checking.\n"
        "• Record a quick 5-question walkthrough of the Streamlit app and clean up README.md before feature freeze on Monday, 21 December 2026."
    )

    add_sec("7. Five organisations that need this use case")
    add_styled_table(doc, ["Organisation", "Why it matters to them", "How the Sprint 3 MVP helps"], [
        ("BMW Group (Munich)", "Builds both cars and motorcycles under the BMW make.", "Motorcycle filtering isolated 43 BMW bike brake complaints (2018–2022) and pulled Recall 20V166000."),
        ("KTM AG (Mattighofen)", "Motorcycle manufacturer dealing with engine stalling and fuel hose recalls.", "Indexed all 285 KTM NHTSA complaints and linked Recalls 17V194000 and 16V854000 inside Streamlit."),
        ("Robert Bosch GmbH", "Supplies motorcycle ABS hardware and stability control sensors.", "Lets engineers filter by OEM and component to check whether issues repeat across multiple bike brands."),
        ("NHTSA ODI (USA)", "Reviews tens of thousands of complaints each year alongside recall files.", "Answers mixed count-and-symptom queries in ~220 ms while verifying CMPLID and CAMPNO numbers."),
        ("Continental AG", "Supplies brake actuators and collision-avoidance radar units.", "Pulls symptom descriptions like phantom AEB braking (VW Atlas Recall 22V152000) next to exact counts."),
    ])

    add_sec("8. Three LinkedIn thought leaders I follow")
    add_styled_table(doc, ["Person", "Profile", "How I used their approach in Sprint 3"], [
        ("Eugene Yan", "linkedin.com/in/eugeneyan", "Tracked real latency (220.1 ms vs. 252.3 ms), looked at individual errors instead of just averages, and kept the pipeline simple."),
        ("Chip Huyen", "linkedin.com/in/chiphuyen", "Kept the SQL store, vector index, router, and Streamlit frontend separated cleanly so each piece is easy to debug."),
        ("Hamel Husain", "linkedin.com/in/hamelhusain", "Audited the test questions against ground-truth data before trusting metrics and did proper error analysis on Q30, Q38, and Q40."),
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
