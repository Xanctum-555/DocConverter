"""MD → DOCX converter."""
from pathlib import Path
from xml.etree import ElementTree as ET

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


def md_to_docx(input_path: str, output_path: str) -> str:
    """Convert a Markdown file to DOCX via HTML intermediary."""
    import markdown as md_lib

    inp = Path(input_path)
    out = Path(output_path)

    if not inp.exists():
        raise FileNotFoundError(f"MD not found: {inp}")
    if out.suffix.lower() != ".docx":
        raise ValueError(f"Output must be .docx: {out}")

    out.parent.mkdir(parents=True, exist_ok=True)

    md_text = inp.read_text(encoding="utf-8")
    html = md_lib.markdown(
        md_text,
        extensions=["extra", "codehilite", "tables", "sane_lists"],
    )
    html = f"<root>{html}</root>"

    root = ET.fromstring(html)
    doc = Document()

    _render_node(root, doc)

    doc.save(str(out))
    return str(out.resolve())


def _render_node(node, doc, list_levels=None):
    """Recursively render HTML tree into python-docx blocks."""
    if list_levels is None:
        list_levels = []

    tag = node.tag.lower()

    if tag == "root":
        for child in node:
            _render_node(child, doc, list_levels)
        return

    if tag == "hr":
        p = doc.add_paragraph()
        run = p.add_run("─" * 50)
        run.font.size = Pt(6)
        run.font.color.rgb = RGBColor(0xAA, 0xAA, 0xAA)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return

    if tag in ("ul", "ol"):
        style = "bullet" if tag == "ul" else "number"
        idx = len(list_levels)
        list_levels = list_levels + [{"style": style, "count": 0}]
        for child in node:
            if child.tag == "li":
                list_levels[idx]["count"] += 1
                _render_node(child, doc, list_levels)
        return

    if tag == "li":
        p = doc.add_paragraph()
        indent = len(list_levels)
        for _ in range(indent):
            cur = p.paragraph_format.left_indent or Pt(0)
            p.paragraph_format.left_indent = cur + Pt(24)

        ls = list_levels[-1]
        if ls["style"] == "bullet":
            p.style = doc.styles["List Bullet"]
        else:
            p.style = doc.styles["List Number"]

        _render_inline(node, p)
        return

    if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
        level = int(tag[1])
        p = doc.add_paragraph()
        try:
            p.style = doc.styles[f"Heading {level}"]
        except KeyError:
            p.style = doc.styles["Normal"]
        _render_inline(node, p)
        return

    if tag == "blockquote":
        p = doc.add_paragraph()
        p.style = doc.styles["Intense Quote"]
        _render_inline(node, p)
        return

    if tag == "pre":
        code_div = node.find("code")
        code_text = code_div.text if code_div is not None else node.text or ""
        p = doc.add_paragraph()
        p.style = doc.styles["Normal"]
        run = p.add_run(code_text.strip("\n"))
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        return

    if tag == "p":
        p = doc.add_paragraph()
        _render_inline(node, p)
        return

    if tag == "table":
        _render_table(node, doc)
        return

    # Fallback: render children
    for child in node:
        _render_node(child, doc, list_levels)


def _render_inline(node, paragraph):
    """Render inline elements into a paragraph."""
    from docx.shared import Pt

    def _process(n, fmt_stack):
        """Walk the tree, yielding (text, format_dict) pairs."""
        tag = n.tag.lower()
        new_fmt = dict(fmt_stack)
        if tag in ("strong", "b"):
            new_fmt["bold"] = True
        if tag in ("em", "i"):
            new_fmt["italic"] = True
        if tag == "code":
            new_fmt["code"] = True
        if tag == "a":
            new_fmt["link"] = True

        if n.text:
            text = n.text
            if text.strip():
                yield (text, new_fmt)

        for child in n:
            yield from _process(child, new_fmt)
            if child.tail:
                tail = child.tail
                if tail.strip():
                    yield (tail, fmt_stack)

    for text, fmt in _process(node, {}):
        text = text.strip()
        if not text:
            continue
        r = paragraph.add_run(text)
        if fmt.get("bold"):
            r.bold = True
        if fmt.get("italic"):
            r.italic = True
        if fmt.get("code"):
            r.font.name = "Consolas"
            r.font.size = Pt(9)
        if fmt.get("link"):
            r.font.color.rgb = RGBColor(0x00, 0x55, 0xCC)
            r.underline = True


def _render_table(table_node, doc):
    """Convert HTML table to docx table."""
    rows = []
    for tr in table_node.findall(".//tr"):
        row = []
        for cell in tr:
            row.append("".join(cell.itertext()).strip())
        if row:
            rows.append(row)

    if not rows:
        return

    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Light Grid Accent 1"

    for i, row_data in enumerate(rows):
        for j, cell_text in enumerate(row_data):
            if j < len(rows[0]):
                t.cell(i, j).text = cell_text

    doc.add_paragraph()  # spacer
