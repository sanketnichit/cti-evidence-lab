"""Render the study's Markdown report with ReportLab (optional dependency)."""
from __future__ import annotations

import argparse
import os
import re
from functools import partial
from html import escape
from pathlib import Path
from posixpath import normpath

ROOT = Path(__file__).resolve().parents[1]
REPORTS = {
    "0.1": ("FEASIBILITY_REPORT_v0.1.md", "Methods preprint v0.1", "CTI_Evidence_Lab_Report.pdf"),
    "0.2": ("PROFILE_COHERENCE_REPORT_v0.2.md", "Interpretation coherence v0.2",
            "CTI_Evidence_Lab_v0.2_Draft.pdf"),
}


def manuscript_fonts():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    candidates = [
        (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts", "arial.ttf", "arialbd.ttf", "consola.ttf"),
        (Path("/usr/share/fonts/truetype/dejavu"), "DejaVuSans.ttf", "DejaVuSans-Bold.ttf", "DejaVuSansMono.ttf"),
        (Path("/System/Library/Fonts/Supplemental"), "Arial.ttf", "Arial Bold.ttf", "Courier New.ttf"),
    ]
    for directory, normal, bold, mono in candidates:
        if all((directory / filename).is_file() for filename in (normal, bold, mono)):
            pdfmetrics.registerFont(TTFont("Manuscript", str(directory / normal)))
            pdfmetrics.registerFont(TTFont("Manuscript-Bold", str(directory / bold)))
            pdfmetrics.registerFont(TTFont("Manuscript-Mono", str(directory / mono)))
            pdfmetrics.registerFontFamily("Manuscript", normal="Manuscript", bold="Manuscript-Bold")
            return "Manuscript", "Manuscript-Bold", "Manuscript-Mono"
    raise RuntimeError("Install the DejaVu Sans and DejaVu Sans Mono fonts to render the v0.2 manuscript")


def inline(text, *, revision="main", mono="Courier"):
    text = escape(text)
    def link(match):
        label, target = match.groups()
        if not target.startswith("https://"):
            location, separator, anchor = target.partition("#")
            target = f"https://github.com/sanketnichit/cti-evidence-lab/blob/{revision}/" + normpath("research/" + location)
            target += separator + anchor
        return f'<link href="{target}" color="#156276">{label}</link>'
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", rf'<font name="{mono}">\1</font>', text)
    return text.replace("×", " x ").replace("—", " - ").replace("–", "-").replace("→", "-&gt;")


def build(destination, *, revision="main", version="0.1"):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted, KeepTogether
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    normal, bold, mono = manuscript_fonts() if version == "0.2" else ("Helvetica", "Helvetica-Bold", "Courier")
    markup = partial(inline, revision=revision, mono=mono)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("ReportBody", fontName=normal, fontSize=10, leading=14, spaceAfter=8, allowWidows=0, allowOrphans=0))
    styles.add(ParagraphStyle("ReportTitle", fontName=bold, fontSize=25, leading=30, textColor=colors.HexColor("#153746"), spaceAfter=15))
    styles.add(ParagraphStyle("ReportHeading", fontName=bold, fontSize=14, leading=19, spaceBefore=15, spaceAfter=9, keepWithNext=True))
    styles.add(ParagraphStyle("ReportSubheading", parent=styles["ReportHeading"], fontSize=11,
                              leading=15, spaceBefore=9, spaceAfter=5))
    styles.add(ParagraphStyle("Cell", fontName=normal, fontSize=8.4, leading=12, alignment=TA_LEFT))
    styles.add(ParagraphStyle("CodeBlock", fontName=mono, fontSize=8 if version == "0.2" else 7,
                              leading=11 if version == "0.2" else 10, spaceAfter=10))
    filename, edition, _ = REPORTS[version]
    lines = (ROOT / "research" / filename).read_text(encoding="utf-8").splitlines()
    story = []
    i = 0
    figure_number = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.startswith("<!--"):
            i += 1
            continue
        if line.startswith("![") and "sequence_counterexample.svg" in line:
            if __package__:
                from .build_query_figure import drawing
            else:
                from build_query_figure import drawing
            figure = [drawing(), Spacer(1, 12)]
            if len(story) >= 2 and isinstance(story[-2], Paragraph) and story[-2].style.name == "ReportHeading":
                figure = story[-2:] + figure
                del story[-2:]
            story.append(KeepTogether(figure))
        elif version == "0.2" and line.startswith("!["):
            if __package__:
                from .publication_figures import drawing
            else:
                from publication_figures import drawing
            caption, path = re.fullmatch(r"!\[([^\]]+)\]\(([^)]+)\)", line).groups()
            figure_number += 1
            story.append(KeepTogether([drawing(Path(path).name, normal),
                                       Paragraph(markup(f"Figure {figure_number}. {caption}"), styles["ReportBody"])]))
        elif version == "0.2" and line == "$$":
            formula = lines[i - 1].removeprefix("<!-- math: ").removesuffix(" -->")
            if not lines[i - 1].startswith("<!-- math: "):
                raise ValueError("Display equation requires a plain-text rendering")
            story.append(Paragraph(markup(formula), styles["ReportBody"]))
            i = lines.index("$$", i + 1)
        elif line.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i]); i += 1
            story.append(Preformatted("\n".join(code), styles["CodeBlock"], maxLineLength=100))
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip("|").split("|")]
                if not all(re.fullmatch(r"[-: ]+", c) for c in cells):
                    rows.append([Paragraph(markup(c), styles["Cell"]) for c in cells])
                i += 1
            widths = [100, 180, 215] if len(rows[0]) == 3 else [495 / len(rows[0])] * len(rows[0])
            if len(rows[0]) == 2 and rows[0][0].getPlainText() == "Source group":
                widths = [165, 330]
            if len(rows[0]) == 3 and rows[0][0].getPlainText() == "Representation":
                widths = [235, 130, 130]
            table = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
            table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e4eef1")),
                                      ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                      ("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.HexColor("#156276")),
                                      ("LINEBELOW", (0, 1), (-1, -1), 0.3, colors.HexColor("#d6dde0")),
                                      ("LEFTPADDING", (0, 0), (-1, -1), 7),
                                      ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                                      ("TOPPADDING", (0, 0), (-1, -1), 5),
                                      ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
            if len(rows) <= 8:
                group = [table]
                if story and isinstance(story[-1], Paragraph) and story[-1].style.name == "ReportHeading":
                    group.insert(0, story.pop())
                story.append(KeepTogether(group))
            else:
                story.append(table)
            story.append(Spacer(1, 12))
            continue
        elif line.startswith("# "):
            story.append(Paragraph(markup(line[2:]), styles["ReportTitle"]))
        elif line.startswith(("## ", "### ")):
            style = "ReportSubheading" if version == "0.2" and line.startswith("### ") else "ReportHeading"
            story.append(Paragraph(markup(line.lstrip("# ")), styles[style]))
        else:
            story.append(Paragraph(markup(line), styles["ReportBody"]))
        i += 1
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#d6dde0"))
        canvas.line(50, 43, A4[0] - 50, 43)
        canvas.setFont(normal, 8)
        canvas.setFillColor(colors.HexColor("#50616b"))
        label = f"CTI Evidence Lab | {edition}"
        if revision != "main":
            label += f" | Artifact {revision[:12]}"
        canvas.drawString(50, 30, label)
        canvas.drawRightString(A4[0] - 50, 30, str(doc.page))
        canvas.restoreState()
    doc = SimpleDocTemplate(str(destination), pagesize=A4, rightMargin=50, leftMargin=50,
                            topMargin=47, bottomMargin=58, title=lines[0].removeprefix("# "),
                            author="Sanket Nichit")
    canvasmaker = partial(Canvas, initialFontName=normal) if version == "0.2" else Canvas
    doc.build(story, onFirstPage=footer, onLaterPages=footer, canvasmaker=canvasmaker)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=REPORTS, default="0.1")
    parser.add_argument("--revision", default="main", help="Commit or branch for links and artifact footer")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    destination = args.output or ROOT / "outputs/submission" / REPORTS[args.version][2]
    print("Report written:", build(destination, version=args.version, revision=args.revision).name)
