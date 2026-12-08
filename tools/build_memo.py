"""Personalize the approved five-page memo layout and export searchable text.

The team-approved PDF layout is the document source. Edit that layout for prose
or equation changes; this script supplies the author line without flattening the
mathematics, hyperlinks, tables or searchable text.
"""
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader, PdfWriter
import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
AUTHORS = ("Jaxon Riley Combs", "James McKenzie", "Bashar Alallawi")

def main():
    font = Path(reportlab.__file__).parent / "fonts" / "Vera.ttf"
    pdfmetrics.registerFont(TTFont("MemoAuthors", str(font)))
    line = "Prepared by: " + ", ".join(AUTHORS)
    assert pdfmetrics.stringWidth(line, "MemoAuthors", 9.5) <= 514
    overlay = BytesIO()
    canvas = Canvas(overlay, pagesize=(612, 792))
    canvas.setFont("MemoAuthors", 9.5)
    canvas.setFillColorRGB(.14117647, .14117647, .14117647)
    canvas.drawString(49.05, 668.8, line)
    canvas.save()
    overlay.seek(0)
    source = PdfReader(ROOT / "tools/memo-layout.pdf")
    assert len(source.pages) == 5
    source.pages[0].merge_page(PdfReader(overlay).pages[0])
    writer = PdfWriter()
    writer.append_pages_from_reader(source)
    writer.add_metadata({"/Title": "Courtside Optimizer - Final Technical Memo",
                         "/Author": "; ".join(AUTHORS),
                         "/Subject": "MSBC 5680 Fall 2026 Track B - V4"})
    output = ROOT / "technical-memo.pdf"
    with output.open("wb") as handle:
        writer.write(handle)
    text = "\n\n".join(page.extract_text() for page in PdfReader(output).pages)
    assert all(name in text for name in AUTHORS)
    assert "[Confirm" not in text
    (ROOT / "technical-memo.txt").write_text("\n".join(line.rstrip() for line in text.splitlines()) + "\n")
    print(f"Built {output} (5 pages) for {', '.join(AUTHORS)}")

if __name__ == "__main__":
    main()
