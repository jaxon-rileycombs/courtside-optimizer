"""Preserve the approved analytical pages and update the five-page named memo.

The team-approved PDF layout is the document source. Edit that layout for prose
or equation changes. This script supplies the author line and rebuilds only the
managerial/source page, preserving the analytical pages and searchable mathematics.
"""
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader, PdfWriter
import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle

ROOT = Path(__file__).resolve().parents[1]
AUTHORS = ("Jaxon Riley Combs", "James McKenzie", "Bashar Alallawi")

def research_page():
    """Revise only the managerial/source page; retain four approved analytical pages."""
    output=BytesIO()
    body=ParagraphStyle('Body',fontName='Helvetica',fontSize=10,leading=11.7,spaceAfter=5,textColor='#30343a')
    heading=ParagraphStyle('Heading',parent=body,fontName='Helvetica-Bold',fontSize=11,leading=12,spaceBefore=4,spaceAfter=4)
    title=ParagraphStyle('Title',parent=heading,fontSize=18,leading=22,spaceAfter=8)
    source=ParagraphStyle('Source',parent=body,fontSize=8.5,leading=10.4,spaceAfter=5)
    def chrome(canvas,doc):
        canvas.setFillColorRGB(.3,.3,.3);canvas.setFont('Helvetica',8)
        canvas.drawString(49,766,'COURTSIDE OPTIMIZER  |  MSBC 5680')
        canvas.drawRightString(563,28,'V4  |  December 2026  |  5')
    doc=SimpleDocTemplate(output,pagesize=(612,792),leftMargin=49,rightMargin=49,topMargin=49,bottomMargin=50)
    rows=[
      ('5. Managerial recommendations and limitations',title),
      ('Recommendations',heading),
      ('Use optimization to plan rotations, not replace scouting. The verified 7.65% benchmark improvement measures preference-model value under the stated inputs, not points or wins. Inspect the actual stint sequence and common-reference trade-offs, including unchanged allocations.',body),
      ('The head-to-head court preserves Colorado\'s interactive five and adds an explicitly estimated opponent five: the highest accepted total season minutes. No starts field is available; unavailable season counts never produce invented starters. Player profiles and opposing placements are scouting context, not optimized assignments or substitutions.',body),
      ('Four Factors organize preparation: shooting, possession security, offensive rebounding and free-throw production. Review observed rates, then explicitly apply coaching priorities and re-optimize. Neutral defensive ratings cannot identify stronger defenders; film-based assessments would be preferable to unsupported proxies. Historical program trends remain context.',body),
      ('Mathematical and course boundaries',heading),
      ('The verified binary MILP, six-rating objective, entry penalty, hard workload caps, play/rest rules and role coverage are unchanged. Genuine course concepts include integer decisions, logical implications, capacity bounds and exact transition linking. Enumeration is not column generation. No flow formulation, binary-continuous linking, either/or Big-M disjunction, nonlinear optimization or piecewise workload penalty is implemented.',body),
      ('Fixed workload-exception, per-minute excess and increasing marginal penalties are proposed in docs/WORKLOAD_EXTENSIONS.md. They require independent hard maxima, defined penalty units, new feasibility/reference checks and separate authorization. No fatigue, injury, chemistry or defensive-matchup coefficients are invented.',body),
      ('Limitations',heading),
      ('Early-season comparisons use different schedules and are unadjusted. Possessions are estimated and source agreement is corroboration, not proof. Additive ratings omit chemistry, movement and validated fatigue effects. Two-minute stints approximate legal opportunities; actual updates are manual, halftime adds no modeled rest and overtime is unsupported. Lead protection and comeback are discretionary preferences, not validated policies. No staff or predictive validation is claimed. Independent course project; no CU Athletics endorsement.',body),
      ('Reproducibility and responsible AI use',heading),
      ('Source, compiled frontend, frozen datasets, raw caches and experiments are included. Install requirements.txt with Python 3.12 and compatible Gurobi access; run python -m streamlit run app.py. Checks: python -m unittest discover -v; python v4_verify.py; node --test frontend/src/*.test.js. See REPLAY_DATA.txt for offline replay. Release 63448a0 remains recoverable; its mathematical inputs and results are preserved.',body),
      ('OpenAI Codex assisted with formulation, implementation, research, data, experiments, tests and documentation; ChatGPT assisted with review. Checks include enumeration, independent solution audits, source reconciliation and regression tests. No language model generates recommendations inside the app. The team remains responsible for verification and explanation.',body),
      ('Sources and supporting documentation',heading),
      ('Official CU/opponent athletics and ESPN: frozen counts, identities and history; source URLs and hashes in data/intelligence.json and data/scouting.json. MODEL.md and DATA.md define the model; docs/BASKETBALL_RESEARCH.md separates research, rules, heuristics and assumptions.',source),
      ('<link href="https://www.basketball-reference.com/about/factors.html" color="#645321">Oliver / Basketball Reference: Four Factors</link>: eFG, TO/(FGA+0.44FTA+TO), ORB/(ORB+opposing DRB), FTM/FGA. These display definitions do not replace V3\'s paired 0.475 possession estimate or FTA/FGA metric.',source),
      ('Conte et al. (2018), Biology of Sport 35:137-143, doi:10.5114/biolsport.2018.71602 (20 close NCAA games); Gómez et al. (2017), J Sports Sci 35:247-254, doi:10.1080/02640414.2016.1161217 (substitution context). Neither validates our objective coefficients. <link href="https://www.ncaa.org/championships/playing-rules/mens-basketball-playing-rules/" color="#645321">Official NCAA men\'s rules</link> supply the regulatory reference. Additional bounded research review and future-work limits are documented.',source),
    ]
    doc.build([Paragraph(text,style) for text,style in rows],onFirstPage=chrome,onLaterPages=chrome)
    output.seek(0)
    assert len(PdfReader(output).pages)==1,'Managerial/source page must fit one page'
    output.seek(0)
    return output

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
    for page in source.pages[:4]:
        writer.add_page(page)
    writer.add_page(PdfReader(research_page()).pages[0])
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
