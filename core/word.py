"""Save finished content as a clean Word (.docx) file. Needs: pip install python-docx"""
import os
import re
import time


def _runs(paragraph, text):
    # **bold** and *italic*
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            paragraph.add_run(part[1:-1]).italic = True
        else:
            paragraph.add_run(part)


def save_docx(folder, title, body, subtitle=""):
    """Write body (Markdown-ish text) to folder/<date>_<title>.docx. Returns the path."""
    from docx import Document
    from docx.shared import Pt, RGBColor

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Helvetica"
    style.font.size = Pt(11)

    doc.add_heading(title, level=0)
    if subtitle:
        p = doc.add_paragraph()
        r = p.add_run(subtitle)
        r.italic = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x77, 0x77, 0x77)

    for raw in body.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            doc.add_heading(m.group(2).strip("* "), level=min(len(m.group(1)), 3))
            continue
        if re.match(r"^\s*([-*_])\1{2,}\s*$", line):  # --- divider
            continue
        m = re.match(r"^\s*[-*•]\s+(.*)", line)
        if m:
            _runs(doc.add_paragraph(style="List Bullet"), m.group(1))
            continue
        m = re.match(r"^\s*\d+[.)]\s+(.*)", line)
        if m:
            _runs(doc.add_paragraph(style="List Number"), m.group(1))
            continue
        _runs(doc.add_paragraph(), line.strip())

    os.makedirs(folder, exist_ok=True)
    safe = "".join(c if c.isalnum() or c in " -_" else "" for c in title)[:60].strip().replace(" ", "_") or "content"
    base = time.strftime("%Y-%m-%d_%H%M%S_") + safe
    path, n = os.path.join(folder, base + ".docx"), 2
    while os.path.exists(path):
        path, n = os.path.join(folder, "%s_%d.docx" % (base, n)), n + 1
    doc.save(path)
    return path
