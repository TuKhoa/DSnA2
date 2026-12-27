"""
[TV3] Script chuyển report/BAO_CAO_TIEU_LUAN_TSP.md (kèm 13 ảnh charts/*.png)
sang file Microsoft Word chuẩn định dạng A4: report/BAO_CAO_TIEU_LUAN_TSP.docx.

Đặc điểm chính:
  - Font mặc định toàn báo cáo: Times New Roman cỡ 13 pt (khóa đủ ascii/hAnsi/eastAsia/cs).
  - Toàn bộ công thức toán học ($...$ và $$...$$) được chuyển qua MathML -> Office MML2OMML.XSL
    thành Equation gốc của Word (<m:oMath>, font Cambria Math) với cỡ chữ to rõ hơn (14 pt inline, 15 pt block).
  - Tự động tô vàng các [Placeholder ...] để nhóm điền thông tin nhanh trước khi xuất PDF.

Cách chạy:
  python scripts/export_report_docx.py
"""

import argparse
import re
from pathlib import Path
from lxml import etree

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor


MML_NS = "http://www.w3.org/1998/Math/MathML"
OMML_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

DEFAULT_XSL_CANDIDATES = [
    Path(r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"),
    Path(r"C:\Program Files (x86)\Microsoft Office\root\Office16\MML2OMML.XSL"),
    Path(r"C:\Program Files\Microsoft Office\Office16\MML2OMML.XSL"),
    Path(r"C:\Program Files\Microsoft Office\Office15\MML2OMML.XSL"),
]


def load_omml_xslt(custom_path: Path | None = None):
    candidates = ([custom_path] if custom_path else []) + DEFAULT_XSL_CANDIDATES
    for p in candidates:
        if p and p.exists():
            return etree.XSLT(etree.parse(str(p)))
    return None


# ============================================================================
# BỘ CHUYỂN ĐỔI LATEX -> MATHML -> WORD EQUATION (<m:oMath>)
# ============================================================================

LATEX_GREEK_OR_IDENT = {
    "\\Theta": ("\u0398", "mi"),
    "\\Omega": ("\u03A9", "mi"),
    "\\Delta": ("\u0394", "mi"),
    "\\Sigma": ("\u03A3", "mi"),
    "\\pi": ("\u03C0", "mi"),
    "\\infty": ("\u221E", "mi"),
    "\\log": ("log", "mi"),
}

LATEX_OPERATORS = {
    "\\sum": "\u2211",
    "\\min": "min",
    "\\max": "max",
    "\\le": "\u2264",
    "\\ge": "\u2265",
    "\\ne": "\u2260",
    "\\approx": "\u2248",
    "\\times": "\u00D7",
    "\\cdot": "\u00B7",
    "\\pm": "\u00B1",
    "\\in": "\u2208",
    "\\notin": "\u2209",
    "\\subseteq": "\u2286",
    "\\setminus": "\u2216",
    "\\cup": "\u222A",
    "\\cap": "\u2229",
    "\\to": "\u2192",
    "\\rightarrow": "\u2192",
    "\\leftarrow": "\u2190",
    "\\Rightarrow": "\u21D2",
    "\\dots": "\u2026",
    "\\ldots": "\u2026",
    "\\{": "{",
    "\\}": "}",
    "\\%": "%",
    "\\_": "_",
    "\\,": "\u2009",
    "\\;": "\u2005",
    "\\quad": "\u2003",
    "\\qquad": "\u2003\u2003",
}


def mml_el(tag: str, text: str | None = None, **attrs):
    el = etree.Element(f"{{{MML_NS}}}{tag}", **attrs)
    if text is not None:
        el.text = text
    return el


def tokenize_latex(expr: str) -> list[tuple[str, str]]:
    """Tách biểu thức LaTeX thành danh sách token phục vụ parser đệ quy."""
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
            continue
        if ch == "\\":
            if i + 1 < n and not expr[i + 1].isalpha():
                tokens.append(("CMD", expr[i:i + 2]))
                i += 2
                continue
            j = i + 1
            while j < n and expr[j].isalpha():
                j += 1
            cmd = expr[i:j]
            i = j
            if cmd == "\\text":
                while i < n and expr[i].isspace():
                    i += 1
                if i < n and expr[i] == "{":
                    depth = 0
                    start = i + 1
                    while i < n:
                        if expr[i] == "{":
                            depth += 1
                        elif expr[i] == "}":
                            depth -= 1
                            if depth == 0:
                                tokens.append(("TEXT", expr[start:i]))
                                i += 1
                                break
                        i += 1
                    continue
            if cmd == "\\begin":
                while i < n and expr[i].isspace():
                    i += 1
                if i < n and expr[i] == "{":
                    end_b = expr.find("}", i + 1)
                    if end_b != -1:
                        tokens.append(("BEGIN", expr[i + 1:end_b]))
                        i = end_b + 1
                        continue
            if cmd == "\\end":
                while i < n and expr[i].isspace():
                    i += 1
                if i < n and expr[i] == "{":
                    end_b = expr.find("}", i + 1)
                    if end_b != -1:
                        tokens.append(("END", expr[i + 1:end_b]))
                        i = end_b + 1
                        continue
            tokens.append(("CMD", cmd))
            continue
        if ch in "{}^_&":
            tokens.append((ch, ch))
            i += 1
            continue
        if ch.isdigit():
            j = i
            while j < n and (expr[j].isdigit() or (expr[j] == "." and j + 1 < n and expr[j + 1].isdigit())):
                j += 1
            tokens.append(("NUM", expr[i:j]))
            i = j
            continue
        if ch.isalpha():
            tokens.append(("ID", ch))
            i += 1
            continue
        tokens.append(("OP", ch))
        i += 1
    return tokens


class LatexParser:
    def __init__(self, tokens: list[tuple[str, str]]):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def pop(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def wrap_row(self, nodes: list):
        if not nodes:
            return mml_el("mrow")
        if len(nodes) == 1:
            return nodes[0]
        row = mml_el("mrow")
        for nd in nodes:
            row.append(nd)
        return row

    def read_delimiter(self) -> str:
        tok = self.peek()
        if not tok:
            return ""
        self.pop()
        t, v = tok
        if v == ".":
            return ""
        if v in ("\\{", "\\}"):
            return v[1]
        if v == "\\|":
            return "\u2016"
        return v

    def parse_atom(self):
        tok = self.peek()
        if not tok:
            return mml_el("mrow")
        t, v = tok

        if t == "{":
            self.pop()
            # Xử lý {,} dùng để tắt khoảng trắng sau dấu phẩy thập phân kiểu Việt Nam (vd 227{,}59)
            if self.peek() == ("OP", ",") and self.pos + 1 < len(self.tokens) and self.tokens[self.pos + 1][0] == "}":
                self.pop()
                self.pop()
                return mml_el("mo", ",", lspace="0em", rspace="0em")
            nodes = self.parse_sequence(stop_types={"}"})
            if self.peek() and self.peek()[0] == "}":
                self.pop()
            return self.wrap_row(nodes)

        if t == "TEXT":
            self.pop()
            clean = v.replace("\\_", "_").replace("\\–", "\u2013")
            # Bảo toàn khoảng trắng biên bằng non-breaking space để MML2OMML không trim mất
            if clean.startswith(" "):
                clean = "\u00A0" + clean[1:]
            if clean.endswith(" "):
                clean = clean[:-1] + "\u00A0"
            return mml_el("mtext", clean)

        if t == "BEGIN" and v == "pmatrix":
            self.pop()
            table = mml_el("mtable")
            current_row = mml_el("mtr")
            cell_nodes = []
            while self.pos < len(self.tokens):
                nxt = self.peek()
                if nxt == ("END", "pmatrix"):
                    self.pop()
                    break
                if nxt == ("CMD", "\\\\"):
                    self.pop()
                    td = mml_el("mtd")
                    td.append(self.wrap_row(cell_nodes))
                    current_row.append(td)
                    table.append(current_row)
                    current_row = mml_el("mtr")
                    cell_nodes = []
                    continue
                if nxt and nxt[0] == "&":
                    self.pop()
                    td = mml_el("mtd")
                    td.append(self.wrap_row(cell_nodes))
                    current_row.append(td)
                    cell_nodes = []
                    continue
                cell_nodes.append(self.parse_scripted_atom())
            if cell_nodes or len(current_row) > 0:
                td = mml_el("mtd")
                td.append(self.wrap_row(cell_nodes))
                current_row.append(td)
                table.append(current_row)
            outer = mml_el("mrow")
            outer.append(mml_el("mo", "("))
            outer.append(table)
            outer.append(mml_el("mo", ")"))
            return outer

        if t == "CMD":
            if v == "\\left":
                self.pop()
                open_d = self.read_delimiter()
                inner = self.parse_sequence(stop_cmds={"\\right"})
                close_d = ""
                if self.peek() == ("CMD", "\\right"):
                    self.pop()
                    close_d = self.read_delimiter()
                row = mml_el("mrow")
                if open_d:
                    row.append(mml_el("mo", open_d, stretchy="true"))
                for nd in inner:
                    row.append(nd)
                if close_d:
                    row.append(mml_el("mo", close_d, stretchy="true"))
                return row

            if v == "\\big":
                self.pop()
                d = self.read_delimiter()
                return mml_el("mo", d)

            if v == "\\frac":
                self.pop()
                num = self.parse_atom()
                den = self.parse_atom()
                fr = mml_el("mfrac")
                fr.append(num)
                fr.append(den)
                return fr

            if v == "\\binom":
                self.pop()
                top = self.parse_atom()
                bot = self.parse_atom()
                fr = mml_el("mfrac", linethickness="0")
                fr.append(top)
                fr.append(bot)
                mf = mml_el("mfenced")
                mf.append(fr)
                return mf

            if v in LATEX_GREEK_OR_IDENT:
                self.pop()
                ch, tag = LATEX_GREEK_OR_IDENT[v]
                return mml_el(tag, ch)

            if v in LATEX_OPERATORS:
                self.pop()
                op_text = LATEX_OPERATORS[v]
                if v in ("\\,", "\\;", "\\quad", "\\qquad"):
                    return mml_el("mtext", op_text)
                return mml_el("mo", op_text)

            self.pop()
            return mml_el("mi", v.lstrip("\\"))

        if t == "NUM":
            self.pop()
            return mml_el("mn", v)

        if t == "ID":
            self.pop()
            return mml_el("mi", v)

        self.pop()
        return mml_el("mo", v)

    def parse_scripted_atom(self):
        base = self.parse_atom()
        sub = None
        sup = None
        while self.pos < len(self.tokens):
            tok = self.peek()
            if tok and tok[0] == "_" and sub is None:
                self.pop()
                sub = self.parse_atom()
            elif tok and tok[0] == "^" and sup is None:
                self.pop()
                sup = self.parse_atom()
            else:
                break

        if sub is None and sup is None:
            return base

        is_big_op = (
            base.tag == f"{{{MML_NS}}}mo"
            and base.text in ("\u2211", "min", "max")
        )
        if is_big_op:
            if sub is not None and sup is not None:
                el = mml_el("munderover")
                el.append(base)
                el.append(sub)
                el.append(sup)
                return el
            if sub is not None:
                el = mml_el("munder")
                el.append(base)
                el.append(sub)
                return el
            el = mml_el("mover")
            el.append(base)
            el.append(sup)
            return el

        if sub is not None and sup is not None:
            el = mml_el("msubsup")
            el.append(base)
            el.append(sub)
            el.append(sup)
            return el
        if sub is not None:
            el = mml_el("msub")
            el.append(base)
            el.append(sub)
            return el
        el = mml_el("msup")
        el.append(base)
        el.append(sup)
        return el

    def parse_sequence(self, stop_types=None, stop_cmds=None) -> list:
        stop_types = stop_types or set()
        stop_cmds = stop_cmds or set()
        nodes = []
        while self.pos < len(self.tokens):
            tok = self.peek()
            if tok[0] in stop_types:
                break
            if tok[0] == "CMD" and tok[1] in stop_cmds:
                break
            if tok[0] == "END":
                break
            nodes.append(self.parse_scripted_atom())
        return nodes


def latex_to_mathml(expr: str):
    tokens = tokenize_latex(expr)
    parser = LatexParser(tokens)
    nodes = parser.parse_sequence()
    math_el = mml_el("math")
    math_el.append(parser.wrap_row(nodes))
    return math_el


def make_math_rpr(size_pt: float, font_name: str = "Cambria Math") -> etree.Element:
    half_pts = str(int(round(size_pt * 2)))
    rpr = etree.Element(f"{{{W_NS}}}rPr")
    rfonts = etree.SubElement(rpr, f"{{{W_NS}}}rFonts")
    rfonts.set(f"{{{W_NS}}}ascii", font_name)
    rfonts.set(f"{{{W_NS}}}hAnsi", font_name)
    rfonts.set(f"{{{W_NS}}}eastAsia", font_name)
    rfonts.set(f"{{{W_NS}}}cs", font_name)
    sz = etree.SubElement(rpr, f"{{{W_NS}}}sz")
    sz.set(f"{{{W_NS}}}val", half_pts)
    szcs = etree.SubElement(rpr, f"{{{W_NS}}}szCs")
    szcs.set(f"{{{W_NS}}}val", half_pts)
    return rpr


def style_omml_element(omath_el: etree.Element, size_pt: float) -> etree.Element:
    """Gắn Cambria Math (hoặc Times New Roman cho chữ thường có dấu) và cỡ chữ lớn hơn vào mọi nút OMML."""
    # Gắn w:rPr lên mọi <m:r> đúng chuẩn OOXML (sau <m:rPr> nếu có, trước <m:t>)
    for mr in omath_el.iter(f"{{{OMML_NS}}}r"):
        for old_rpr in list(mr.findall(f"{{{W_NS}}}rPr")):
            mr.remove(old_rpr)
        has_normal = mr.find(f"{{{OMML_NS}}}rPr/{{{OMML_NS}}}nor") is not None
        font_name = "Times New Roman" if has_normal else "Cambria Math"
        new_rpr = make_math_rpr(size_pt, font_name=font_name)
        mr_pr = mr.find(f"{{{OMML_NS}}}rPr")
        insert_idx = list(mr).index(mr_pr) + 1 if mr_pr is not None else 0
        mr.insert(insert_idx, new_rpr)

    # Cập nhật <m:ctrlPr> cho ký hiệu lớn (∑, phân số, ngoặc, chỉ số)
    pr_tags = ("naryPr", "fPr", "dPr", "sSupPr", "sSubPr", "sSubSupPr", "limLowPr", "limUppPr", "mPr")
    for tag in pr_tags:
        for pr in omath_el.iter(f"{{{OMML_NS}}}{tag}"):
            ctrl = pr.find(f"{{{OMML_NS}}}ctrlPr")
            if ctrl is None:
                ctrl = etree.SubElement(pr, f"{{{OMML_NS}}}ctrlPr")
            for old_rpr in list(ctrl.findall(f"{{{W_NS}}}rPr")):
                ctrl.remove(old_rpr)
            ctrl.append(make_math_rpr(size_pt, font_name="Cambria Math"))

    return omath_el


def latex_to_omml(expr: str, xslt, size_pt: float):
    """Chuyển chuỗi LaTeX sang phần tử XML <m:oMath> hoàn chỉnh."""
    mml = latex_to_mathml(expr)
    res_tree = xslt(mml)
    omath = res_tree.getroot()
    return style_omml_element(omath, size_pt)


def append_omml_to_paragraph(paragraph, expr: str, xslt, size_pt: float, is_block: bool = False) -> None:
    if xslt is None:
        # Dự phòng nếu máy không có MML2OMML.XSL
        emit_text_with_placeholders(paragraph, expr, italic=True, font_name="Cambria Math", font_size=size_pt)
        return
    omath = latex_to_omml(expr, xslt, size_pt)
    if is_block:
        omath_para = etree.Element(f"{{{OMML_NS}}}oMathPara")
        para_pr = etree.SubElement(omath_para, f"{{{OMML_NS}}}oMathParaPr")
        jc = etree.SubElement(para_pr, f"{{{OMML_NS}}}jc")
        jc.set(f"{{{OMML_NS}}}val", "center")
        omath_para.append(omath)
        paragraph._p.append(omath_para)
    else:
        paragraph._p.append(omath)


# ============================================================================
# KHÓA FONT TIMES NEW ROMAN 13 PT & PHÂN TÍCH MARKDOWN
# ============================================================================

def enforce_rpr_font(rpr_el, font_name: str = "Times New Roman", size_pt: float | None = None) -> None:
    """Khóa đủ 4 slot font XML và xóa thuộc tính theme để Word luôn dùng Times New Roman."""
    rfonts = rpr_el.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr_el.insert(0, rfonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if qn(attr) in rfonts.attrib:
            del rfonts.attrib[qn(attr)]
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), font_name)

    if size_pt is not None:
        half_pts = str(int(round(size_pt * 2)))
        for tag in ("w:sz", "w:szCs"):
            node = rpr_el.find(qn(tag))
            if node is None:
                node = OxmlElement(tag)
                rpr_el.append(node)
            node.set(qn("w:val"), half_pts)


def set_run_font(run, font_name: str = "Times New Roman", size_pt: float = 13) -> None:
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    rpr = run._r.get_or_add_rPr()
    enforce_rpr_font(rpr, font_name=font_name, size_pt=size_pt)


INLINE_TOKEN_RE = re.compile(
    r"(\[[^\]]+\]\([^)]+\)|`[^`]+`|\*\*.*?\*\*|\$[^$]+\$|\*[^*\n]+\*|\[(?:Điền|Chèn ảnh)[^\]]*\])"
)


def emit_text_with_placeholders(
    paragraph,
    chunk: str,
    bold: bool = False,
    italic: bool = False,
    font_name: str = "Times New Roman",
    font_size: float = 13,
    color=None,
) -> None:
    """Tạo run cho văn bản thường, tự tô vàng nếu chứa [Điền ...] hoặc [Chèn ảnh ...]."""
    ph_re = re.compile(r"(\[(?:Điền|Chèn ảnh)[^\]]*\])")
    for part in ph_re.split(chunk):
        if not part:
            continue
        run = paragraph.add_run(part)
        set_run_font(run, font_name=font_name, size_pt=font_size)
        run.bold = bold
        run.italic = italic
        if color is not None:
            run.font.color.rgb = color
        if ph_re.fullmatch(part):
            run.bold = True
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW


def add_formatted_runs(
    paragraph,
    text: str,
    xslt=None,
    base_bold: bool = False,
    base_italic: bool = False,
    font_size: float = 13,
    math_size: float = 14,
) -> None:
    """Phân tích inline markdown (**bold**, *italic*, `code`, [link](url), $math$, [placeholder])."""
    pos = 0
    for m in INLINE_TOKEN_RE.finditer(text):
        if m.start() > pos:
            emit_text_with_placeholders(
                paragraph,
                text[pos:m.start()],
                bold=base_bold,
                italic=base_italic,
                font_size=font_size,
            )
        tok = m.group(0)
        if tok.startswith("[") and "](" in tok and tok.endswith(")"):
            label = tok[1:tok.index("](")]
            emit_text_with_placeholders(
                paragraph,
                label,
                bold=base_bold,
                italic=base_italic,
                font_size=font_size,
                color=RGBColor(0x1F, 0x4E, 0x79),
            )
        elif tok.startswith("`") and tok.endswith("`"):
            inner = tok[1:-1]
            is_ph = inner.startswith("[Điền") or inner.startswith("[Chèn ảnh")
            run = paragraph.add_run(inner)
            if is_ph:
                set_run_font(run, font_name="Times New Roman", size_pt=font_size)
                run.bold = True
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
            else:
                set_run_font(run, font_name="Consolas", size_pt=max(10.5, font_size - 1.5))
                run.bold = base_bold
                run.font.color.rgb = RGBColor(0x22, 0x33, 0x44)
        elif tok.startswith("**") and tok.endswith("**"):
            inner = tok[2:-2]
            add_formatted_runs(
                paragraph,
                inner,
                xslt=xslt,
                base_bold=True,
                base_italic=base_italic,
                font_size=font_size,
                math_size=math_size,
            )
        elif tok.startswith("$") and tok.endswith("$"):
            append_omml_to_paragraph(paragraph, tok[1:-1], xslt, size_pt=math_size, is_block=False)
        elif tok.startswith("*") and tok.endswith("*"):
            inner = tok[1:-1]
            add_formatted_runs(
                paragraph,
                inner,
                xslt=xslt,
                base_bold=base_bold,
                base_italic=True,
                font_size=font_size,
                math_size=math_size,
            )
        elif tok.startswith("["):
            emit_text_with_placeholders(
                paragraph,
                tok,
                bold=True,
                italic=base_italic,
                font_size=font_size,
            )
        pos = m.end()

    if pos < len(text):
        emit_text_with_placeholders(
            paragraph,
            text[pos:],
            bold=base_bold,
            italic=base_italic,
            font_size=font_size,
        )


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="888888"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="444444"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def add_field(paragraph, field_text: str) -> None:
    run = paragraph.add_run()
    set_run_font(run, font_name="Times New Roman", size_pt=13)
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_text))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.0)
    section.different_first_page_header_footer = True

    # Khóa docDefaults trong styles.xml thành Times New Roman 13 pt
    styles_el = doc.styles.element
    doc_defaults = styles_el.find(qn("w:docDefaults"))
    if doc_defaults is None:
        doc_defaults = OxmlElement("w:docDefaults")
        styles_el.insert(0, doc_defaults)
    rpr_def = doc_defaults.find(qn("w:rPrDefault"))
    if rpr_def is None:
        rpr_def = OxmlElement("w:rPrDefault")
        doc_defaults.insert(0, rpr_def)
    inner_rpr = rpr_def.find(qn("w:rPr"))
    if inner_rpr is None:
        inner_rpr = OxmlElement("w:rPr")
        rpr_def.append(inner_rpr)
    enforce_rpr_font(inner_rpr, font_name="Times New Roman", size_pt=13)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    enforce_rpr_font(normal.element.get_or_add_rPr(), font_name="Times New Roman", size_pt=13)
    normal.paragraph_format.line_spacing = 1.2
    normal.paragraph_format.space_after = Pt(5)

    for level, size, color in (
        ("Heading 1", 16, RGBColor(0x1B, 0x36, 0x5D)),
        ("Heading 2", 14.5, RGBColor(0x1F, 0x4E, 0x79)),
        ("Heading 3", 13.5, RGBColor(0x2E, 0x5B, 0x88)),
    ):
        st = doc.styles[level]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        enforce_rpr_font(st.element.get_or_add_rPr(), font_name="Times New Roman", size_pt=size)
        st.paragraph_format.space_before = Pt(12 if level == "Heading 1" else 9)
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.keep_with_next = True

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("Trang ")
    set_run_font(r, font_name="Times New Roman", size_pt=12)
    add_field(fp, "PAGE")


def add_heading_with_math(doc: Document, text: str, level: int, xslt) -> None:
    sizes = {1: 16.0, 2: 14.5, 3: 13.5}
    colors = {
        1: RGBColor(0x1B, 0x36, 0x5D),
        2: RGBColor(0x1F, 0x4E, 0x79),
        3: RGBColor(0x2E, 0x5B, 0x88),
    }
    p = doc.add_heading("", level=level)
    sz = sizes[level]
    col = colors[level]
    parts = re.split(r"(`[^`]+`|\$[^$]+\$)", text.strip())
    for part in parts:
        if not part:
            continue
        if part.startswith("`") and part.endswith("`"):
            r = p.add_run(part[1:-1])
            set_run_font(r, font_name="Consolas", size_pt=max(11.5, sz - 1.5))
            r.bold = True
            r.font.color.rgb = col
        elif part.startswith("$") and part.endswith("$"):
            append_omml_to_paragraph(p, part[1:-1], xslt, size_pt=max(14.5, sz), is_block=False)
        else:
            emit_text_with_placeholders(p, part, bold=True, font_name="Times New Roman", font_size=sz, color=col)


def add_cover_and_toc(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    emit_text_with_placeholders(p, "TRƯỜNG ĐẠI HỌC MỞ THÀNH PHỐ HỒ CHÍ MINH\n", bold=True, font_size=14)
    emit_text_with_placeholders(p, "KHOA ĐÀO TẠO ĐẶC BIỆT\n", bold=True, font_size=14)

    sp = doc.add_paragraph()
    sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sp.paragraph_format.space_before = Pt(42)
    r = sp.add_run("BÁO CÁO TIỂU LUẬN\nHỌC PHẦN: PHÂN TÍCH VÀ THIẾT KẾ THUẬT TOÁN")
    set_run_font(r, font_name="Times New Roman", size_pt=19)
    r.bold = True
    r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    tp = doc.add_paragraph()
    tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp.paragraph_format.space_before = Pt(18)
    tp.paragraph_format.space_after = Pt(36)
    rt = tp.add_run("ĐỀ 2: BÀI TOÁN NGƯỜI BÁN HÀNG\n(TRAVELING SALESPERSON PROBLEM — TSP)")
    set_run_font(rt, font_name="Times New Roman", size_pt=16)
    rt.bold = True
    rt.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)

    meta_rows = [
        ("Mã lớp", "COSC23040"),
        ("Giảng viên hướng dẫn", "Dương Thái Bảo"),
        ("Thành viên 1 (TV1)", "Nguyễn Đình Đăng Khoa — 2351010101 (33%)"),
        ("Thành viên 2 (TV2)", "Nguyễn Trung Kiên — 2351010106 (33%)"),
        ("Thành viên 3 (TV3)", "Từ Ngọc Anh Khoa — 2351010103 (34%)"),
    ]
    tbl = doc.add_table(rows=len(meta_rows), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    for idx, (k, v) in enumerate(meta_rows):
        row = tbl.rows[idx]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Cm(6.2)
        c1.width = Cm(9.6)
        set_cell_margins(c0, 90, 90, 120, 120)
        set_cell_margins(c1, 90, 90, 120, 120)
        set_cell_shading(c0, "F2F5F9")
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        emit_text_with_placeholders(p0, k, bold=True, font_size=13)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        emit_text_with_placeholders(p1, v, font_size=13)

    yr = doc.add_paragraph()
    yr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    yr.paragraph_format.space_before = Pt(48)
    ry = yr.add_run("Năm học 2026")
    set_run_font(ry, font_name="Times New Roman", size_pt=13)
    ry.bold = True

    doc.add_page_break()

    h_toc = doc.add_heading("", level=1)
    h_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rtoc = h_toc.add_run("MỤC LỤC")
    set_run_font(rtoc, font_name="Times New Roman", size_pt=16)
    rtoc.bold = True
    rtoc.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rn = note.add_run("(Mở bằng Microsoft Word: nhấn Ctrl + A rồi phím F9 để cập nhật số trang mục lục)")
    set_run_font(rn, font_name="Times New Roman", size_pt=11.5)
    rn.italic = True
    rn.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    toc_p = doc.add_paragraph()
    add_field(toc_p, 'TOC \\o "1-3" \\h \\z \\u')
    doc.add_page_break()


def add_code_block(doc: Document, lines: list[str]) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.0)
    set_cell_shading(cell, "F5F7FA")
    set_cell_margins(cell, 90, 90, 140, 120)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>'
        '<w:left w:val="single" w:sz="18" w:space="0" w:color="2F5597"/>'
        '</w:tcBorders>'
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run("\n".join(lines))
    set_run_font(run, font_name="Consolas", size_pt=10)
    run.font.color.rgb = RGBColor(0x1F, 0x23, 0x28)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def parse_alignments(sep_line: str) -> list[WD_ALIGN_PARAGRAPH]:
    cells = [c.strip() for c in sep_line.strip().strip("|").split("|")]
    aligns = []
    for c in cells:
        if c.startswith(":") and c.endswith(":"):
            aligns.append(WD_ALIGN_PARAGRAPH.CENTER)
        elif c.endswith(":"):
            aligns.append(WD_ALIGN_PARAGRAPH.RIGHT)
        else:
            aligns.append(WD_ALIGN_PARAGRAPH.LEFT)
    return aligns


def add_markdown_table(doc: Document, table_lines: list[str], xslt, has_caption_below: bool = False) -> None:
    if len(table_lines) < 2:
        return
    headers = [c.strip() for c in table_lines[0].strip().strip("|").split("|")]
    aligns = parse_alignments(table_lines[1])
    data_rows = []
    for line in table_lines[2:]:
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        while len(cols) < len(headers):
            cols.append("")
        data_rows.append(cols[:len(headers)])

    tbl = doc.add_table(rows=1 + len(data_rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for j, text in enumerate(headers):
        cell = hdr_row.cells[j]
        set_cell_shading(cell, "D9E2F3")
        set_cell_margins(cell, 70, 70, 90, 90)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = aligns[j] if j < len(aligns) else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        add_formatted_runs(p, text, xslt=xslt, base_bold=True, font_size=12, math_size=13)

    for i, row_vals in enumerate(data_rows):
        row = tbl.rows[i + 1]
        is_last = (i == len(data_rows) - 1)
        for j, text in enumerate(row_vals):
            cell = row.cells[j]
            if i % 2 == 1:
                set_cell_shading(cell, "FAFBFD")
            set_cell_margins(cell, 65, 65, 90, 90)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = aligns[j] if j < len(aligns) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            if is_last and has_caption_below:
                p.paragraph_format.keep_with_next = True
            add_formatted_runs(p, text, xslt=xslt, font_size=12, math_size=13)

    if not has_caption_below:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(3)


def convert_markdown_to_docx(md_path: Path, docx_path: Path, xslt) -> dict:
    doc = Document()
    configure_document(doc)
    add_cover_and_toc(doc)

    lines = md_path.read_text(encoding="utf-8").splitlines()
    stats = {"headings": 0, "tables": 0, "code_blocks": 0, "images": 0, "math_blocks": 0}

    i = 0
    while i < len(lines) and not lines[i].startswith("### Cấu hình máy"):
        i += 1
    if i < len(lines):
        add_heading_with_math(doc, "Thông Tin Chung & Phân Công Nhiệm Vụ", level=1, xslt=xslt)
        stats["headings"] += 1
        start_tbl = 0
        for idx in range(i):
            if lines[idx].startswith("### Danh sách thành viên"):
                start_tbl = idx
                break
        if start_tbl > 0:
            sub_lines = lines[start_tbl:i]
            j = 0
            while j < len(sub_lines):
                ln = sub_lines[j].strip()
                if ln.startswith("### "):
                    add_heading_with_math(doc, ln[4:], level=2, xslt=xslt)
                    stats["headings"] += 1
                    j += 1
                elif ln.startswith("|"):
                    tbl_blk = []
                    while j < len(sub_lines) and sub_lines[j].strip().startswith("|"):
                        tbl_blk.append(sub_lines[j])
                        j += 1
                    add_markdown_table(doc, tbl_blk, xslt=xslt)
                    stats["tables"] += 1
                else:
                    j += 1

    while i < len(lines):
        raw = lines[i]
        line = raw.strip()

        if not line or line == "---":
            i += 1
            continue

        if line.startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            add_code_block(doc, code_lines)
            stats["code_blocks"] += 1
            continue

        if line.startswith("$$"):
            math_lines = []
            if line.endswith("$$") and len(line) > 4:
                math_lines.append(line[2:-2])
                i += 1
            else:
                if len(line) > 2:
                    math_lines.append(line[2:])
                i += 1
                while i < len(lines):
                    cur = lines[i].strip()
                    if cur.endswith("$$"):
                        if len(cur) > 2:
                            math_lines.append(cur[:-2])
                        i += 1
                        break
                    math_lines.append(cur)
                    i += 1
            mp = doc.add_paragraph()
            mp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            mp.paragraph_format.space_before = Pt(6)
            mp.paragraph_format.space_after = Pt(8)
            append_omml_to_paragraph(mp, " ".join(math_lines).strip(), xslt, size_pt=15.0, is_block=True)
            stats["math_blocks"] += 1
            continue

        img_m = re.match(r"^!\[(.*?)\]\((.+?)\)$", line)
        if img_m:
            rel_path = img_m.group(2).strip()
            img_path = (md_path.parent / rel_path).resolve()
            if img_path.exists():
                ip = doc.add_paragraph()
                ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
                ip.paragraph_format.space_before = Pt(4)
                ip.paragraph_format.space_after = Pt(1)
                ip.paragraph_format.keep_with_next = True
                ip.add_run().add_picture(str(img_path), width=Cm(14.3))
                stats["images"] += 1
            else:
                wp = doc.add_paragraph()
                emit_text_with_placeholders(wp, f"[Thiếu ảnh: {img_path}]")
            i += 1
            continue

        if line.startswith("|"):
            tbl_blk = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_blk.append(lines[i])
                i += 1
            k = i
            while k < len(lines) and not lines[k].strip():
                k += 1
            has_cap = k < len(lines) and lines[k].strip().startswith("*Bảng ") and lines[k].strip().endswith("*")
            add_markdown_table(doc, tbl_blk, xslt=xslt, has_caption_below=has_cap)
            stats["tables"] += 1
            continue

        if line.startswith("#### "):
            add_heading_with_math(doc, line[5:], level=3, xslt=xslt)
            stats["headings"] += 1
            i += 1
            continue
        if line.startswith("### "):
            add_heading_with_math(doc, line[4:], level=2, xslt=xslt)
            stats["headings"] += 1
            i += 1
            continue
        if line.startswith("## "):
            if line[3:].strip().startswith("Chương "):
                doc.add_page_break()
            add_heading_with_math(doc, line[3:], level=1, xslt=xslt)
            stats["headings"] += 1
            i += 1
            continue

        if (line.startswith("*Hình ") or line.startswith("*Bảng ")) and line.endswith("*"):
            cp = doc.add_paragraph()
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.space_before = Pt(3)
            cp.paragraph_format.space_after = Pt(6)
            add_formatted_runs(cp, line[1:-1], xslt=xslt, base_italic=True, font_size=13, math_size=14)
            i += 1
            continue

        indent_spaces = len(raw) - len(raw.lstrip(" "))
        if line.startswith("- "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75 + 0.55 * (indent_spaces // 2))
            p.paragraph_format.first_line_indent = Cm(-0.35)
            p.paragraph_format.space_after = Pt(3)
            add_formatted_runs(p, "• " + line[2:], xslt=xslt, font_size=13, math_size=14)
            i += 1
            continue

        num_m = re.match(r"^(\d+\.)\s+(.*)$", line)
        if num_m:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.65 + 0.55 * (indent_spaces // 2))
            p.paragraph_format.first_line_indent = Cm(-0.45)
            p.paragraph_format.space_after = Pt(4)
            add_formatted_runs(p, f"**{num_m.group(1)}** {num_m.group(2)}", xslt=xslt, font_size=13, math_size=14)
            i += 1
            continue

        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if line.startswith("**Bảng "):
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
        add_formatted_runs(p, line, xslt=xslt, font_size=13, math_size=14)
        i += 1

    docx_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(docx_path))
    return stats


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Xuất báo cáo TSP từ Markdown sang Word (.docx) với Equation OMML")
    parser.add_argument("--input", type=Path, default=root / "report" / "BAO_CAO_TIEU_LUAN_TSP.md")
    parser.add_argument("--output", type=Path, default=root / "report" / "BAO_CAO_TIEU_LUAN_TSP.docx")
    parser.add_argument("--omml-xsl", type=Path, default=None, help="Đường dẫn tới MML2OMML.XSL của Office")
    args = parser.parse_args()

    xslt = load_omml_xslt(args.omml_xsl)
    print(f"[INFO] OMML XSLT loaded: {xslt is not None}")
    stats = convert_markdown_to_docx(args.input, args.output, xslt=xslt)
    print(f"[DONE] Da xuat Word: {args.output}")
    print(f"[STATS] {stats}")


if __name__ == "__main__":
    main()
