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
            self.drawString(54, 750, "Progress Report 2: AutoRecall Copilot | Mohammed Zain (38001477)")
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

    story.append(Paragraph("Progress Report 2: AutoRecall Copilot", title_style))
    story.append(Paragraph("An Evaluated Agentic RAG System for Early Detection of Car and Motorcycle Defects", subtitle_style))
    story.append(Paragraph(
        "Mohammed Zain (Matriculation No. 38001477) &nbsp;|&nbsp; Supervisor: Prof. Dr. Humera Noor Minhas<br/>"
        "Program: MSc Data Science, University of Europe for Applied Sciences &nbsp;|&nbsp; Reporting Period: Sprint 2, 10 to 23 November 2026",
        meta_style
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#cbd5e1'), spaceBefore=0, spaceAfter=8))

    story.append(Paragraph("1. Summary", h1_style))
    story.append(Paragraph(
        "For Sprint 2 (10 to 23 November 2026), my focus was getting the vector store built, finishing all 45 test questions, "
        "and running the two baseline systems before Monday's deadline. Progress Report 1 went in late, so I started Sprint 2 work early "
        "to make sure this one wasn't delayed.",
        body_style
    ))
    story.append(Paragraph(
        "Right away, the baseline numbers showed something interesting. Basic RAG handled symptom questions pretty well (85.0% accuracy) "
        "since vector similarity matches complaint wording cleanly. Counting questions were a completely different story though. Both Plain LLM "
        "and Basic RAG got <b>0.0% exact count accuracy</b>. Why? Because Basic RAG only pulls 5 text chunks into the prompt, so it just guesses "
        "small counts from those 5 snippets instead of scanning the dataset. Plain LLM also had a <b>0.0% valid citation rate</b> since it can't "
        "look up real NHTSA Complaint IDs or Recall Campaign Numbers. That makes the Sprint 3 DuckDB SQL agent necessary if anyone wants numbers they can trust. "
        "Overall status: caught up and back on schedule.",
        body_style
    ))

    story.append(Paragraph("2. Project overview", h1_style))
    story.append(Paragraph(
        "AutoRecall Copilot helps quality and safety engineers look up US NHTSA consumer complaints and safety recalls using plain English. "
        "Every answer is supposed to point back to real Complaint IDs (CMPLID) or Recall Campaign Numbers (CAMPNO). Since this is an applied "
        "capstone rather than a theory thesis, I'm comparing three setups on the exact same 45 questions: <b>(1) Plain LLM</b> (answers straight "
        "from model memory with no data attached), <b>(2) Basic RAG</b> (pulls the 5 closest complaint texts from ChromaDB using all-MiniLM-L6-v2), "
        "and <b>(3) Agentic RAG</b> (planned for Sprint 3: routes each question to DuckDB SQL, ChromaDB vector search, or both, then checks every cited ID against DuckDB). "
        "There are 15 text questions, 15 SQL count questions, and 15 mixed questions (18 are about motorcycles).",
        body_style
    ))

    story.append(Paragraph("3. Sprint 2 plan vs. actual progress", h1_style))
    t1_data = [
        [Paragraph("Planned Task", th_style), Paragraph("Status", th_style), Paragraph("Notes", th_style)],
        [Paragraph("Vector store indexing", td_bold), Paragraph("Done", td_style),
         Paragraph("Built <code>src/retrieval/vector_store.py</code> with ChromaDB, <code>all-MiniLM-L6-v2</code>, and vehicle-type metadata tags.", td_style)],
        [Paragraph("Finish 45 test questions", td_bold), Paragraph("Done", td_style),
         Paragraph("Saved <code>eval/benchmark_45q.json</code> with 45 questions (15 text, 15 SQL, 15 mixed; 18 motorcycles) and reference answers.", td_style)],
        [Paragraph("Plain LLM &amp; Basic RAG baselines", td_bold), Paragraph("Done", td_style),
         Paragraph("Added both baselines in <code>src/agent/baselines.py</code>.", td_style)],
        [Paragraph("Run baseline evaluation", td_bold), Paragraph("Done", td_style),
         Paragraph("Tested all 45 questions and logged scores in <code>eval/baseline_results.json</code>.", td_style)],
        [Paragraph("Progress Report 2 &amp; LinkedIn post", td_bold), Paragraph("Done", td_style),
         Paragraph("Ready on time for 23 November 2026, pushed to GitHub with Sprint 2 AI chat notes.", td_style)],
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

    story.append(Paragraph("4. What I did and found in Sprint 2", h1_style))
    story.append(Paragraph(
        "<b>Splitting DuckDB and ChromaDB:</b> <code>autorecall.duckdb</code> holds 1,006,636 complaints and 209,408 recall entries for 2015–2025. "
        "Embedding all one million complaints on my laptop CPU wasn't realistic. It would have taken over a day and burned gigabytes of RAM. "
        "So I kept the full million-row tables in DuckDB, where SQL counts finish in under 50 milliseconds, and used ChromaDB only for motorcycle complaints plus targeted passenger car clusters.",
        body_style
    ))

    story.append(Paragraph("<b>Baseline numbers (eval/baseline_results.json):</b>", body_style))
    eval_data = [
        [Paragraph("Metric", th_style), Paragraph("Plain LLM", th_style), Paragraph("Basic RAG (Top-5)", th_style), Paragraph("DuckDB SQL", th_style)],
        [Paragraph("Overall Accuracy", td_bold), Paragraph("36.7%", td_style), Paragraph("48.3%", td_style), Paragraph("100.0% (SQL queries)", td_style)],
        [Paragraph("Text Questions", td_bold), Paragraph("60.0%", td_style), Paragraph("<b>85.0%</b>", td_style), Paragraph("N/A", td_style)],
        [Paragraph("SQL Questions", td_bold), Paragraph("15.0%", td_style), Paragraph("10.0%", td_style), Paragraph("<b>100.0%</b>", td_style)],
        [Paragraph("Mixed Questions", td_bold), Paragraph("35.0%", td_style), Paragraph("50.0%", td_style), Paragraph("N/A", td_style)],
        [Paragraph("Exact Count Accuracy", td_bold), Paragraph("<b>0.0%</b>", td_style), Paragraph("<b>0.0%</b>", td_style), Paragraph("<b>100.0%</b>", td_style)],
        [Paragraph("Hit Rate @ 5", td_bold), Paragraph("N/A", td_style), Paragraph("<b>75.6%</b> (86.7% text)", td_style), Paragraph("N/A", td_style)],
        [Paragraph("Valid Citations", td_bold), Paragraph("<b>0.0%</b>", td_style), Paragraph("<b>66.7%</b>", td_style), Paragraph("<b>100.0%</b>", td_style)],
    ]
    t2 = Table(eval_data, colWidths=[2.2 * inch, 1.5 * inch, 1.7 * inch, 1.6 * inch])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(t2)
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>What stood out:</b> When I tested Basic RAG on BMW R1200GS rear brake complaints (<i>'How many complaints were filed for BMW R1200GS rear brake pressure loss between 2018 and 2022?'</i>), "
        "it pulled 5 real complaints describing soft brake pedals. Then it answered <i>'around 5 complaints'</i> because 5 chunks were all it saw. Checking DuckDB directly gives 43 brake complaints. "
        "Plain LLM had the opposite problem: it knew general stories about famous recalls (like Hyundai engines), but couldn't give one real CMPLID or CAMPNO. Also, leaving <code>vehicle_category</code> "
        "unfiltered inside ChromaDB lets the million car complaints bury the 5,591 motorcycle records, so motorcycle filtering has to stay on by default.",
        body_style
    ))

    story.append(Paragraph("5. Delays, changes, and takeaways", h1_style))
    story.append(Paragraph(
        "Submitting Report 1 late on 22 November was my own poor time planning, so I pushed hard this sprint to turn Report 2 in on time. "
        "Architecture-wise, dropping full 1M-row vector embedding in favor of DuckDB + targeted ChromaDB indexing was the biggest change from my early notes. "
        "It saved hours of compute with zero downside on count accuracy. Building the 45-question file early also helped a lot. Now I have exact failure metrics that Sprint 3 needs to beat.",
        body_style
    ))

    story.append(Paragraph("6. Plan for Sprint 3 (24 November to 7 December 2026)", h1_style))
    story.append(Paragraph(
        "• Write the agent router in <code>src/agent/</code> so counting questions run DuckDB SQL and symptom questions run filtered ChromaDB search.<br/>"
        "• Add an ID check against DuckDB before returning any CMPLID or CAMPNO to the user.<br/>"
        "• Put together a Streamlit app showing the answer, SQL used, retrieved complaints, and verified IDs.<br/>"
        "• Run the three-way evaluation across all 45 questions and submit Progress Report 3 + LinkedIn Post 3 on 7 December 2026.",
        body_style
    ))

    story.append(Paragraph("7. Five organisations that need this", h1_style))
    org_data = [
        [Paragraph("Organisation", th_style), Paragraph("Why it matters to them", th_style), Paragraph("How it helps", th_style)],
        [Paragraph("BMW Group (Munich)", td_bold), Paragraph("Sells both cars and motorcycles under BMW.", td_style),
         Paragraph("Filtering bikes away from cars stops low-volume brake issues from being buried.", td_style)],
        [Paragraph("KTM AG (Austria)", td_bold), Paragraph("Focused motorcycle OEM dealing with strict US and EU safety rules.", td_style),
         Paragraph("Helps safety teams cross-check NHTSA complaint trends against warranty reports faster.", td_style)],
        [Paragraph("Robert Bosch GmbH", td_bold), Paragraph("Builds motorcycle ABS and stability units for multiple brands.", td_style),
         Paragraph("Makes it easier to see if brake complaints point to a shared part or one bike model.", td_style)],
        [Paragraph("NHTSA ODI (USA)", td_bold), Paragraph("Reviews tens of thousands of owner filings every year.", td_style),
         Paragraph("Combines exact failure counts with symptom text in one place.", td_style)],
        [Paragraph("Continental AG", td_bold), Paragraph("Supplies brake actuators and electronic rider-aid sensors.", td_style),
         Paragraph("Tracks field complaints across OEMs to catch hardware issues sooner.", td_style)],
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
        [Paragraph("Person", th_style), Paragraph("Profile", th_style), Paragraph("What I took from them", th_style)],
        [Paragraph("Eugene Yan", td_bold), Paragraph("linkedin.com/in/eugeneyan", td_style),
         Paragraph("Explains RAG trade-offs and latency clearly instead of hiding behind hype.", td_style)],
        [Paragraph("Chip Huyen", td_bold), Paragraph("linkedin.com/in/chiphuyen", td_style),
         Paragraph("Shows why boring storage decisions (like SQL alongside vectors) matter in real ML systems.", td_style)],
        [Paragraph("Hamel Husain", td_bold), Paragraph("linkedin.com/in/hamelhusain", td_style),
         Paragraph("Pushes building custom benchmarks and reading actual failure cases instead of trusting generic leaderboards.", td_style)],
    ]
    t4 = Table(leader_data, colWidths=[1.4 * inch, 1.8 * inch, 3.8 * inch])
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
    run_title = p_title.add_run("Progress Report 2: AutoRecall Copilot")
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
        "Program: MSc Data Science, University of Europe for Applied Sciences | Reporting Period: Sprint 2, 10 to 23 November 2026"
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
        "For Sprint 2 (10 to 23 November 2026), my focus was getting the vector store built, finishing all 45 test questions, "
        "and running the two baseline systems before Monday's deadline. Progress Report 1 went in late, so I started Sprint 2 work early "
        "to make sure this one wasn't delayed.\n\n"
        "Right away, the baseline numbers showed something interesting. Basic RAG handled symptom questions pretty well (85.0% accuracy) "
        "since vector similarity matches complaint wording cleanly. Counting questions were a completely different story though. Both Plain LLM "
        "and Basic RAG got 0.0% exact count accuracy. Why? Because Basic RAG only pulls 5 text chunks into the prompt, so it just guesses small "
        "counts from those 5 snippets instead of scanning the dataset. Plain LLM also had a 0.0% valid citation rate since it can't look up real "
        "NHTSA Complaint IDs or Recall Campaign Numbers. That makes the Sprint 3 DuckDB SQL agent necessary if anyone wants numbers they can trust. "
        "Overall status: caught up and back on schedule."
    )

    add_sec("2. Project overview")
    doc.add_paragraph(
        "AutoRecall Copilot helps quality and safety engineers look up US NHTSA consumer complaints and safety recalls using plain English. "
        "Every answer is supposed to point back to real Complaint IDs (CMPLID) or Recall Campaign Numbers (CAMPNO). Since this is an applied "
        "capstone rather than a theory thesis, I'm comparing three setups on the exact same 45 questions: (1) Plain LLM (answers straight "
        "from model memory with no data attached), (2) Basic RAG (pulls the 5 closest complaint texts from ChromaDB using all-MiniLM-L6-v2), "
        "and (3) Agentic RAG (planned for Sprint 3: routes each question to DuckDB SQL, ChromaDB vector search, or both, then checks every cited ID against DuckDB). "
        "There are 15 text questions, 15 SQL count questions, and 15 mixed questions (18 are about motorcycles)."
    )

    add_sec("3. Sprint 2 plan vs. actual progress")
    add_styled_table(doc, ["Planned Task", "Status", "Notes"], [
        ("Vector store indexing", "Done", "Built src/retrieval/vector_store.py with ChromaDB, all-MiniLM-L6-v2, and vehicle-type metadata tags."),
        ("Finish 45 test questions", "Done", "Saved eval/benchmark_45q.json with 45 questions (15 text, 15 SQL, 15 mixed; 18 motorcycles) and reference answers."),
        ("Plain LLM & Basic RAG baselines", "Done", "Added both baselines in src/agent/baselines.py."),
        ("Run baseline evaluation", "Done", "Tested all 45 questions and logged scores in eval/baseline_results.json."),
        ("Progress Report 2 & LinkedIn post", "Done", "Ready on time for 23 November 2026, pushed to GitHub with Sprint 2 AI chat notes."),
    ])

    add_sec("4. What I did and found in Sprint 2")
    doc.add_paragraph(
        "Splitting DuckDB and ChromaDB: autorecall.duckdb holds 1,006,636 complaints and 209,408 recall entries for 2015-2025. "
        "Embedding all one million complaints on my laptop CPU wasn't realistic. It would have taken over a day and burned gigabytes of RAM. "
        "So I kept the full million-row tables in DuckDB, where SQL counts finish in under 50 milliseconds, and used ChromaDB only for motorcycle complaints plus targeted passenger car clusters."
    )
    doc.add_paragraph("Baseline numbers (eval/baseline_results.json):")
    add_styled_table(doc, ["Metric", "Plain LLM", "Basic RAG (Top-5)", "DuckDB SQL"], [
        ("Overall Accuracy", "36.7%", "48.3%", "100.0% (SQL queries)"),
        ("Text Questions", "60.0%", "85.0%", "N/A"),
        ("SQL Questions", "15.0%", "10.0%", "100.0%"),
        ("Mixed Questions", "35.0%", "50.0%", "N/A"),
        ("Exact Count Accuracy", "0.0%", "0.0%", "100.0%"),
        ("Hit Rate @ 5", "N/A", "75.6% (86.7% text)", "N/A"),
        ("Valid Citations", "0.0%", "66.7%", "100.0%"),
    ])
    doc.add_paragraph(
        "What stood out: When I tested Basic RAG on BMW R1200GS rear brake complaints ('How many complaints were filed for BMW R1200GS rear brake pressure loss between 2018 and 2022?'), "
        "it pulled 5 real complaints describing soft brake pedals. Then it answered 'around 5 complaints' because 5 chunks were all it saw. Checking DuckDB directly gives 43 brake complaints. "
        "Plain LLM had the opposite problem: it knew general stories about famous recalls (like Hyundai engines), but couldn't give one real CMPLID or CAMPNO. Also, leaving vehicle_category "
        "unfiltered inside ChromaDB lets the million car complaints bury the 5,591 motorcycle records, so motorcycle filtering has to stay on by default."
    )

    add_sec("5. Delays, changes, and takeaways")
    doc.add_paragraph(
        "Submitting Report 1 late on 22 November was my own poor time planning, so I pushed hard this sprint to turn Report 2 in on time. "
        "Architecture-wise, dropping full 1M-row vector embedding in favor of DuckDB + targeted ChromaDB indexing was the biggest change from my early notes. "
        "It saved hours of compute with zero downside on count accuracy. Building the 45-question file early also helped a lot. Now I have exact failure metrics that Sprint 3 needs to beat."
    )

    add_sec("6. Plan for Sprint 3 (24 November to 7 December 2026)")
    doc.add_paragraph(
        "• Write the agent router in src/agent/ so counting questions run DuckDB SQL and symptom questions run filtered ChromaDB search.\n"
        "• Add an ID check against DuckDB before returning any CMPLID or CAMPNO to the user.\n"
        "• Put together a Streamlit app showing the answer, SQL used, retrieved complaints, and verified IDs.\n"
        "• Run the three-way evaluation across all 45 questions and submit Progress Report 3 + LinkedIn Post 3 on 7 December 2026."
    )

    add_sec("7. Five organisations that need this")
    add_styled_table(doc, ["Organisation", "Why it matters to them", "How it helps"], [
        ("BMW Group (Munich)", "Sells both cars and motorcycles under BMW.", "Filtering bikes away from cars stops low-volume brake issues from being buried."),
        ("KTM AG (Austria)", "Focused motorcycle OEM dealing with strict US and EU safety rules.", "Helps safety teams cross-check NHTSA complaint trends against warranty reports faster."),
        ("Robert Bosch GmbH", "Builds motorcycle ABS and stability units for multiple brands.", "Makes it easier to see if brake complaints point to a shared part or one bike model."),
        ("NHTSA ODI (USA)", "Reviews tens of thousands of owner filings every year.", "Combines exact failure counts with symptom text in one place."),
        ("Continental AG", "Supplies brake actuators and electronic rider-aid sensors.", "Tracks field complaints across OEMs to catch hardware issues sooner."),
    ])

    add_sec("8. Three LinkedIn thought leaders I follow")
    add_styled_table(doc, ["Person", "Profile", "What I took from them"], [
        ("Eugene Yan", "linkedin.com/in/eugeneyan", "Explains RAG trade-offs and latency clearly instead of hiding behind hype."),
        ("Chip Huyen", "linkedin.com/in/chiphuyen", "Shows why boring storage decisions (like SQL alongside vectors) matter in real ML systems."),
        ("Hamel Husain", "linkedin.com/in/hamelhusain", "Pushes building custom benchmarks and reading actual failure cases instead of trusting generic leaderboards."),
    ])

    doc.save(output_path)
    print(f"DOCX successfully generated at: {output_path}")


if __name__ == "__main__":
    workspace_pdf = r'c:\Users\Mohammed Zain\Capstone Project\Progress_Report_2_AutoRecall_Copilot.pdf'
    workspace_docx = r'c:\Users\Mohammed Zain\Capstone Project\Progress_Report_2_AutoRecall_Copilot.docx'
    sem3_pdf = r'd:\Germany\MSc Data Science\Sem 3\Progress_Report_2_AutoRecall_Copilot.pdf'
    sem3_docx = r'd:\Germany\MSc Data Science\Sem 3\Progress_Report_2_AutoRecall_Copilot.docx'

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

    safe_copy(workspace_pdf, os.path.join(downloads_dir, 'Progress_Report_2_AutoRecall_Copilot.pdf'))
    safe_copy(workspace_docx, os.path.join(downloads_dir, 'Progress_Report_2_AutoRecall_Copilot.docx'))

    if os.path.exists(desktop_dir):
        safe_copy(workspace_pdf, os.path.join(desktop_dir, 'Progress_Report_2_AutoRecall_Copilot.pdf'))
        safe_copy(workspace_docx, os.path.join(desktop_dir, 'Progress_Report_2_AutoRecall_Copilot.docx'))

    print("Humanised Report 2 generation and sync complete!")
