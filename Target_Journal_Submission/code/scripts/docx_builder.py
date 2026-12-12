"""Minimal manuscript writer on python-docx: A4, single column, continuous line numbers + page numbers (Frontiers requirement),
inline *italic* / **bold** / ^superscript^ / ~subscript~ markup, figures and tables with captions, hanging-indent reference list."""
import re
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, Mm, RGBColor

FONT = "Times New Roman"
TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\^.+?\^|~.+?~)")

def _set_font(run, size=None, bold=None, italic=None):
    run.font.name = FONT; run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    if size: run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic

def add_runs(par, text, size=11, bold=False, italic=False):
    for part in TOKEN.split(text):
        if not part: continue
        b, i, sup, sub = bold, italic, False, False
        if part.startswith("**") and part.endswith("**") and len(part) > 4: part = part[2:-2]; b = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2: part = part[1:-1]; i = True
        elif part.startswith("^") and part.endswith("^") and len(part) > 2: part = part[1:-1]; sup = True
        elif part.startswith("~") and part.endswith("~") and len(part) > 2: part = part[1:-1]; sub = True
        r = par.add_run(part); _set_font(r, size, b, i); r.font.superscript = sup or None; r.font.subscript = sub or None

def _field(par, instr, size=9):
    r = par.add_run(); _set_font(r, size)
    for t, txt in (("begin", None), (None, instr), ("end", None)):
        if t: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
        else: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        r._r.append(e)

class Manuscript:
    def __init__(self, line_numbers=True, base_size=11):
        self.doc = Document(); self.size = base_size; self.fig_n = 0; self.tab_n = 0
        s = self.doc.sections[0]; s.page_width, s.page_height = Mm(210), Mm(297)
        s.left_margin = s.right_margin = Cm(2.5); s.top_margin = s.bottom_margin = Cm(2.5)
        st = self.doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(base_size); st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        if line_numbers:
            ln = OxmlElement("w:lnNumType"); ln.set(qn("w:countBy"), "1"); ln.set(qn("w:restart"), "continuous"); ln.set(qn("w:distance"), "360"); s._sectPr.append(ln)
        fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; _field(fp, "PAGE")
        for hn, sz in (("Heading 1", 13), ("Heading 2", 11.5), ("Heading 3", 11)):
            h = self.doc.styles[hn]; h.font.name = FONT
            rf = h.element.rPr.rFonts
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"): rf.attrib.pop(qn(a), None)
            rf.set(qn("w:ascii"), FONT); rf.set(qn("w:hAnsi"), FONT); h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0); h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
            h.paragraph_format.space_before = Pt(10); h.paragraph_format.space_after = Pt(4); h.paragraph_format.keep_with_next = True
        self.doc.styles["Heading 3"].font.italic = True

    def title(self, text):
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; add_runs(p, text, 16, bold=True); p.paragraph_format.space_after = Pt(8)
    def para(self, text, size=None, align=None, space_after=None, italic=False, bold=False, indent=None, keep_next=False):
        p = self.doc.add_paragraph(); add_runs(p, text, size or self.size, bold=bold, italic=italic)
        if align == "justify": p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if space_after is not None: p.paragraph_format.space_after = Pt(space_after)
        if indent: p.paragraph_format.left_indent = Cm(indent)
        p.paragraph_format.keep_with_next = keep_next
        return p
    def h(self, text, level=1): return self.doc.add_heading(text, level=level)
    def bullet(self, text):
        p = self.doc.add_paragraph(style="List Bullet"); add_runs(p, text, self.size); return p

    def figure(self, path, caption, width_mm=170):
        self.fig_n += 1; p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path), width=Mm(min(width_mm, 160)))   # A4 text width with 2.5 cm margins
        c = self.doc.add_paragraph(); add_runs(c, f"**Figure {self.fig_n}.** {caption}", 9.5); c.paragraph_format.space_after = Pt(10)
        return self.fig_n

    def table(self, df, caption, font=8, col_widths_mm=None, note=None):
        self.tab_n += 1; c = self.doc.add_paragraph(); add_runs(c, f"**Table {self.tab_n}.** {caption}", 9.5); c.paragraph_format.keep_with_next = True; c.paragraph_format.space_after = Pt(3)
        t = self.doc.add_table(rows=1, cols=len(df.columns)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for j, col in enumerate(df.columns):
            cell = t.rows[0].cells[j]; cell.text = ""; add_runs(cell.paragraphs[0], str(col), font, bold=True)
            tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), "E7E9ED"); tcPr.append(shd)
        for _, row in df.iterrows():
            cells = t.add_row().cells
            for j, v in enumerate(row):
                cells[j].text = ""; add_runs(cells[j].paragraphs[0], "" if v is None else str(v), font)
        for r in t.rows:
            for j, cell in enumerate(r.cells):
                for p in cell.paragraphs: p.paragraph_format.space_after = Pt(0)
                if col_widths_mm: cell.width = Mm(col_widths_mm[j])
        if note: n = self.doc.add_paragraph(); add_runs(n, note, 8.5); n.paragraph_format.space_after = Pt(10)
        else: self.doc.add_paragraph().paragraph_format.space_after = Pt(4)
        return self.tab_n

    def references(self, refs):
        for r in refs:
            p = self.doc.add_paragraph(); add_runs(p, r, 10); p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.first_line_indent = Cm(-0.8); p.paragraph_format.space_after = Pt(3)
    def page_break(self): self.doc.add_page_break()
    def save(self, path, title=""):
        cp = self.doc.core_properties
        import datetime
        cp.author = "Bhargav Teja P N; Rajay Vedaraj I S"; cp.last_modified_by = "Rajay Vedaraj I S"; cp.comments = ""; cp.keywords = ""; cp.subject = ""; cp.category = ""
        cp.created = cp.modified = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0, tzinfo=None); cp.revision = 1
        if title: cp.title = title
        self.doc.save(str(path))
