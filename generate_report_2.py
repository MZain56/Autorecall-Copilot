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
        "In Sprint 2 (10 to 23 November 2026), I set up the ChromaDB vector store, finished writing all 45 test questions in the evaluation benchmark, "
        "and ran the first baseline checks for Plain LLM and Basic RAG. Since I submitted Progress Report 1 late, I made sure to push hard on Sprint 2 "
        "tasks early so this report and its files are ready on time for Monday, 23 November 2026.",
        body_style
    ))
    story.append(Paragraph(
        "The main thing I confirmed in this sprint is simple: basic RAG cannot count. When asked about symptoms, Basic RAG got 85.0% accuracy on text "
        "questions because vector search finds matching complaint descriptions well. However, on counting questions, both Plain LLM and Basic RAG got "
        "<b>0.0% exact count accuracy</b>. Basic RAG only looks at the top 5 chunks it pulls from the vector database, so it guesses small numbers instead "
        "of counting the full dataset. Plain LLM also failed to give a single valid NHTSA Complaint ID or Recall Campaign Number (0.0% citations). "
        "These results show why the Sprint 3 agent needs a proper DuckDB SQL tool alongside vector search. "
        "<b>Overall status:</b> On track and caught up to schedule.",
        body_style
    ))

    story.append(Paragraph("2. The project in brief", h1_style))
    story.append(Paragraph(
        "AutoRecall Copilot is a Q&amp;A tool that helps automotive quality and safety engineers search through official US NHTSA consumer complaints and recall tables. "
        "Rather than guessing, it is meant to check real records and show the exact Complaint ID (CMPLID) or Recall Campaign Number (CAMPNO) behind every answer. "
        "Because this is a practical capstone project rather than a theoretical thesis, my goal is to test three systems side-by-side on the exact same 45 questions: "
        "<b>(1) Plain LLM</b> (answers from memory with no files), <b>(2) Basic RAG</b> (searches ChromaDB for the top 5 similar descriptions), and "
        "<b>(3) Agentic RAG</b> (planned for Sprint 3: routes questions to DuckDB SQL, ChromaDB, or both, and checks every ID against the database). "
        "The 45 questions are split into 15 text, 15 SQL count, and 15 mixed questions, with 18 focused specifically on motorcycles.",
        body_style
    ))

    story.append(Paragraph("3. Status against the project plan", h1_style))
    t1_data = [
        [Paragraph("Planned in Sprint 2", th_style), Paragraph("Status", th_style), Paragraph("Details", th_style)],
        [Paragraph("Vector store indexing", td_bold), Paragraph("Done", td_style),
         Paragraph("Wrote <code>src/retrieval/vector_store.py</code> using ChromaDB and <code>all-MiniLM-L6-v2</code> embeddings with vehicle-type metadata tags.", td_style)],
        [Paragraph("Complete 45-question test set", td_bold), Paragraph("Done", td_style),
         Paragraph("Saved all 45 questions in <code>eval/benchmark_45q.json</code> (15 text, 15 SQL, 15 mixed; 18 about motorcycles) along with reference answers and record IDs.", td_style)],
        [Paragraph("Plain LLM &amp; Basic RAG baselines", td_bold), Paragraph("Done", td_style),
         Paragraph("Implemented both baselines in <code>src/agent/baselines.py</code> so they can run through the entire benchmark automatically.", td_style)],
        [Paragraph("First baseline evaluation run", td_bold), Paragraph("Done", td_style),
         Paragraph("Evaluated all 45 questions and saved the numbers to <code>eval/baseline_results.json</code>.", td_style)],
        [Paragraph("Progress Report 2 &amp; LinkedIn post", td_bold), Paragraph("Done on time", td_style),
         Paragraph("Submitted on schedule on 23 November 2026 along with the updated GitHub code, LinkedIn post 2, and the AI chat log.", td_style)],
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

    story.append(Paragraph("4. What I built and found in Sprint 2", h1_style))
    story.append(Paragraph(
        "<b>Why I kept DuckDB and ChromaDB separate:</b> There are 1,006,636 complaints in <code>autorecall.duckdb</code> for the 2015–2025 window. "
        "Converting all 1 million complaints into vector embeddings on my laptop would take well over a full day of CPU time and eat up several gigabytes "
        "of memory. Instead of doing that, I kept all 1,006,636 complaints and 209,408 recall entries inside DuckDB, where SQL counts run in under 50 milliseconds. "
        "For ChromaDB, I focused on embedding motorcycle complaints and key car defect clusters so vector indexing stays fast locally.",
        body_style
    ))

    story.append(Paragraph("<b>Baseline numbers across all 45 questions (eval/baseline_results.json):</b>", body_style))
    eval_data = [
        [Paragraph("Evaluation Metric", th_style), Paragraph("Plain LLM", th_style), Paragraph("Basic RAG (Top-5)", th_style), Paragraph("DuckDB SQL", th_style)],
        [Paragraph("Overall Accuracy", td_bold), Paragraph("36.7%", td_style), Paragraph("48.3%", td_style), Paragraph("100.0% (SQL queries)", td_style)],
        [Paragraph("Text Questions", td_bold), Paragraph("60.0%", td_style), Paragraph("<b>85.0%</b>", td_style), Paragraph("N/A", td_style)],
        [Paragraph("Structured SQL Questions", td_bold), Paragraph("15.0%", td_style), Paragraph("10.0%", td_style), Paragraph("<b>100.0%</b>", td_style)],
        [Paragraph("Mixed Questions", td_bold), Paragraph("35.0%", td_style), Paragraph("50.0%", td_style), Paragraph("N/A", td_style)],
        [Paragraph("Exact Count Accuracy", td_bold), Paragraph("<b>0.0%</b>", td_style), Paragraph("<b>0.0%</b>", td_style), Paragraph("<b>100.0%</b>", td_style)],
        [Paragraph("Retrieval Hit Rate @ 5", td_bold), Paragraph("N/A", td_style), Paragraph("<b>75.6%</b> (86.7% text)", td_style), Paragraph("N/A", td_style)],
        [Paragraph("Valid Citation Rate", td_bold), Paragraph("<b>0.0%</b>", td_style), Paragraph("<b>66.7%</b>", td_style), Paragraph("<b>100.0%</b>", td_style)],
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
        "<b>Main takeaways from the tests:</b> When I tested the BMW R1200GS rear brake question (<i>'How many complaints were filed for BMW R1200GS rear brake pressure loss between 2018 and 2022?'</i>), "
        "Basic RAG pulled 5 fitting complaint descriptions about soft brake pedals, then told me there were 'approximately 5 complaints' because that was all it saw in its prompt. "
        "Checking DuckDB directly shows 43 verified brake complaints. Plain LLM gave decent general summaries for famous recalls, yet it could not give a single valid Complaint ID or Recall Campaign Number (0.0% citations). "
        "I also saw that searching without filtering by vehicle type lets the 1 million car complaints push motorcycle results down, so gating by vehicle type before running vector search is essential.",
        body_style
    ))

    story.append(Paragraph("5. Delays, changes, and what I learned", h1_style))
    story.append(Paragraph(
        "After submitting Progress Report 1 late on 22 November, I worked straight through the Sprint 2 tasks so Progress Report 2 is in on time. "
        "Originally I thought about embedding the entire complaints table into ChromaDB, but trying to run that locally showed right away how slow 1M+ embeddings are on a laptop. "
        "Moving all counting and filtering into DuckDB and keeping ChromaDB strictly for symptom text cut indexing time drastically without hurting search quality. "
        "Putting the 45-question test file together before building the agent made everything clearer, since I now have exact failure numbers from Basic RAG that the Sprint 3 agent has to beat.",
        body_style
    ))

    story.append(Paragraph("6. Next steps (Sprint 3: 24 November to 7 December 2026)", h1_style))
    story.append(Paragraph(
        "• Build the Agent Router in <code>src/agent/</code> with two tools: one for DuckDB SQL queries and one for ChromaDB symptom search (with motorcycle/car filtering).<br/>"
        "• Add a check that verifies cited CMPLID and CAMPNO numbers against DuckDB before showing the answer.<br/>"
        "• Build a simple Streamlit app where a user can type a question, inspect the SQL query and retrieved complaint texts, and see the cited IDs.<br/>"
        "• Run the first full comparison across Plain LLM, Basic RAG, and Agentic RAG, then submit Progress Report 3 and LinkedIn Post 3 by Monday, 7 December 2026.",
        body_style
    ))

    story.append(Paragraph("7. Five organisations that need this use case", h1_style))
    org_data = [
        [Paragraph("Organisation", th_style), Paragraph("Why it matters to them", th_style), Paragraph("How it helps", th_style)],
        [Paragraph("BMW Group (Munich)", td_bold), Paragraph("Builds both cars and motorcycles under the BMW brand.", td_style),
         Paragraph("Separating motorcycles from cars keeps low-volume bike brake issues from getting lost under car complaints.", td_style)],
        [Paragraph("KTM AG (Austria)", td_bold), Paragraph("Focused motorcycle maker with strict safety reporting across Europe and the US.", td_style),
         Paragraph("Lets engineers compare NHTSA defect complaints against their internal warranty issues much faster.", td_style)],
        [Paragraph("Robert Bosch GmbH", td_bold), Paragraph("Supplies motorcycle ABS units and stability sensors across many brands.", td_style),
         Paragraph("Helps check whether field complaints point to a shared Bosch part or a model-specific assembly issue.", td_style)],
        [Paragraph("NHTSA ODI (USA)", td_bold), Paragraph("Reviews tens of thousands of owner complaints each year to decide on recalls.", td_style),
         Paragraph("Automates counting defect spikes while pulling representative driver descriptions at the same time.", td_style)],
        [Paragraph("Continental AG", td_bold), Paragraph("Builds brake modulators, actuators, and electronic rider-aid sensors.", td_style),
         Paragraph("Tracks field complaints across different OEMs to spot recurring brake or sensor glitches early.", td_style)],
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
        [Paragraph("Person", th_style), Paragraph("Profile", th_style), Paragraph("What I took from their writing", th_style)],
        [Paragraph("Eugene Yan", td_bold), Paragraph("linkedin.com/in/eugeneyan", td_style),
         Paragraph("Writes plainly about search, RAG, latency, and why naive setups fail in practice rather than hiding behind buzzwords.", td_style)],
        [Paragraph("Chip Huyen", td_bold), Paragraph("linkedin.com/in/chiphuyen", td_style),
         Paragraph("Breaks down practical ML system design clearly, especially how storage choices (like SQL vs. vectors) affect reliability.", td_style)],
        [Paragraph("Hamel Husain", td_bold), Paragraph("linkedin.com/in/hamelhusain", td_style),
         Paragraph("Focuses on building real task-specific test sets and looking at actual failure cases instead of trusting generic benchmarks.", td_style)],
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
        "In Sprint 2 (10 to 23 November 2026), I set up the ChromaDB vector store, finished writing all 45 test questions in the evaluation benchmark, "
        "and ran the first baseline checks for Plain LLM and Basic RAG. Since I submitted Progress Report 1 late, I made sure to push hard on Sprint 2 "
        "tasks early so this report and its files are ready on time for Monday, 23 November 2026.\n\n"
        "The main thing I confirmed in this sprint is simple: basic RAG cannot count. When asked about symptoms, Basic RAG got 85.0% accuracy on text "
        "questions because vector search finds matching complaint descriptions well. However, on counting questions, both Plain LLM and Basic RAG got "
        "0.0% exact count accuracy. Basic RAG only looks at the top 5 chunks it pulls from the vector database, so it guesses small numbers instead of "
        "counting the full dataset. Plain LLM also failed to give a single valid NHTSA Complaint ID or Recall Campaign Number (0.0% citations). "
        "These results show why the Sprint 3 agent needs a proper DuckDB SQL tool alongside vector search. Overall status: On track and caught up to schedule."
    )

    add_sec("2. The project in brief")
    doc.add_paragraph(
        "AutoRecall Copilot is a Q&A tool that helps automotive quality and safety engineers search through official US NHTSA consumer complaints and recall tables. "
        "Rather than guessing, it is meant to check real records and show the exact Complaint ID (CMPLID) or Recall Campaign Number (CAMPNO) behind every answer. "
        "Because this is a practical capstone project rather than a theoretical thesis, my goal is to test three systems side-by-side on the exact same 45 questions: "
        "(1) Plain LLM (answers from memory with no files), (2) Basic RAG (searches ChromaDB for the top 5 similar descriptions), and "
        "(3) Agentic RAG (planned for Sprint 3: routes questions to DuckDB SQL, ChromaDB, or both, and checks every ID against the database). "
        "The 45 questions are split into 15 text, 15 SQL count, and 15 mixed questions, with 18 focused specifically on motorcycles."
    )

    add_sec("3. Status against the project plan")
    add_styled_table(doc, ["Planned in Sprint 2", "Status", "Details"], [
        ("Vector store indexing", "Done", "Wrote src/retrieval/vector_store.py using ChromaDB and all-MiniLM-L6-v2 embeddings with vehicle-type metadata tags."),
        ("Complete 45-question test set", "Done", "Saved all 45 questions in eval/benchmark_45q.json (15 text, 15 SQL, 15 mixed; 18 about motorcycles) along with reference answers and record IDs."),
        ("Plain LLM & Basic RAG baselines", "Done", "Implemented both baselines in src/agent/baselines.py so they can run through the entire benchmark automatically."),
        ("First baseline evaluation run", "Done", "Evaluated all 45 questions and saved the numbers to eval/baseline_results.json."),
        ("Progress Report 2 & LinkedIn post", "Done on time", "Submitted on schedule on 23 November 2026 along with the updated GitHub code, LinkedIn post 2, and the AI chat log."),
    ])

    add_sec("4. What I built and found in Sprint 2")
    doc.add_paragraph(
        "Why I kept DuckDB and ChromaDB separate: There are 1,006,636 complaints in autorecall.duckdb for the 2015–2025 window. "
        "Converting all 1 million complaints into vector embeddings on my laptop would take well over a full day of CPU time and eat up several gigabytes "
        "of memory. Instead of doing that, I kept all 1,006,636 complaints and 209,408 recall entries inside DuckDB, where SQL counts run in under 50 milliseconds. "
        "For ChromaDB, I focused on embedding motorcycle complaints and key car defect clusters so vector indexing stays fast locally."
    )
    doc.add_paragraph("Baseline numbers across all 45 questions (eval/baseline_results.json):")
    add_styled_table(doc, ["Evaluation Metric", "Plain LLM", "Basic RAG (Top-5)", "DuckDB SQL"], [
        ("Overall Accuracy", "36.7%", "48.3%", "100.0% (SQL queries)"),
        ("Text Questions", "60.0%", "85.0%", "N/A"),
        ("Structured SQL Questions", "15.0%", "10.0%", "100.0%"),
        ("Mixed Questions", "35.0%", "50.0%", "N/A"),
        ("Exact Count Accuracy", "0.0%", "0.0%", "100.0%"),
        ("Retrieval Hit Rate @ 5", "N/A", "75.6% (86.7% text)", "N/A"),
        ("Valid Citation Rate", "0.0%", "66.7%", "100.0%"),
    ])
    doc.add_paragraph(
        "Main takeaways from the tests: When I tested the BMW R1200GS rear brake question ('How many complaints were filed for BMW R1200GS rear brake pressure loss between 2018 and 2022?'), "
        "Basic RAG pulled 5 fitting complaint descriptions about soft brake pedals, then told me there were 'approximately 5 complaints' because that was all it saw in its prompt. "
        "Checking DuckDB directly shows 43 verified brake complaints. Plain LLM gave decent general summaries for famous recalls, yet it could not give a single valid Complaint ID or Recall Campaign Number (0.0% citations). "
        "I also saw that searching without filtering by vehicle type lets the 1 million car complaints push motorcycle results down, so gating by vehicle type before running vector search is essential."
    )

    add_sec("5. Delays, changes, and what I learned")
    doc.add_paragraph(
        "After submitting Progress Report 1 late on 22 November, I worked straight through the Sprint 2 tasks so Progress Report 2 is in on time. "
        "Originally I thought about embedding the entire complaints table into ChromaDB, but trying to run that locally showed right away how slow 1M+ embeddings are on a laptop. "
        "Moving all counting and filtering into DuckDB and keeping ChromaDB strictly for symptom text cut indexing time drastically without hurting search quality. "
        "Putting the 45-question test file together before building the agent made everything clearer, since I now have exact failure numbers from Basic RAG that the Sprint 3 agent has to beat."
    )

    add_sec("6. Next steps (Sprint 3: 24 November to 7 December 2026)")
    doc.add_paragraph(
        "• Build the Agent Router in src/agent/ with two tools: one for DuckDB SQL queries and one for ChromaDB symptom search (with motorcycle/car filtering).\n"
        "• Add a check that verifies cited CMPLID and CAMPNO numbers against DuckDB before showing the answer.\n"
        "• Build a simple Streamlit app where a user can type a question, inspect the SQL query and retrieved complaint texts, and see the cited IDs.\n"
        "• Run the first full comparison across Plain LLM, Basic RAG, and Agentic RAG, then submit Progress Report 3 and LinkedIn Post 3 by Monday, 7 December 2026."
    )

    add_sec("7. Five organisations that need this use case")
    add_styled_table(doc, ["Organisation", "Why it matters to them", "How it helps"], [
        ("BMW Group (Munich)", "Builds both cars and motorcycles under the BMW brand.", "Separating motorcycles from cars keeps low-volume bike brake issues from getting lost under car complaints."),
        ("KTM AG (Austria)", "Focused motorcycle maker with strict safety reporting across Europe and the US.", "Lets engineers compare NHTSA defect complaints against their internal warranty issues much faster."),
        ("Robert Bosch GmbH", "Supplies motorcycle ABS units and stability sensors across many brands.", "Helps check whether field complaints point to a shared Bosch part or a model-specific assembly issue."),
        ("NHTSA ODI (USA)", "Reviews tens of thousands of owner complaints each year to decide on recalls.", "Automates counting defect spikes while pulling representative driver descriptions at the same time."),
        ("Continental AG", "Builds brake modulators, actuators, and electronic rider-aid sensors.", "Tracks field complaints across different OEMs to spot recurring brake or sensor glitches early."),
    ])

    add_sec("8. Three LinkedIn thought leaders I follow")
    add_styled_table(doc, ["Person", "Profile", "What I took from their writing"], [
        ("Eugene Yan", "linkedin.com/in/eugeneyan", "Writes plainly about search, RAG, latency, and why naive setups fail in practice rather than hiding behind buzzwords."),
        ("Chip Huyen", "linkedin.com/in/chiphuyen", "Breaks down practical ML system design clearly, especially how storage choices (like SQL vs. vectors) affect reliability."),
        ("Hamel Husain", "linkedin.com/in/hamelhusain", "Focuses on building real task-specific test sets and looking at actual failure cases instead of trusting generic benchmarks."),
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
