"""Preserve the approved data/model/experiment pages and update the named memo.

The team-approved PDF layout is the document source. Edit that layout for prose
or equation changes. This script supplies the author line and rebuilds only the
opening and managerial/source pages, preserving the data/model/experiment pages.
"""
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader, PdfWriter
import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle

ROOT = Path(__file__).resolve().parents[1]
AUTHORS = ("Jaxon Riley Combs", "James McKenzie", "Bashar Alallawi")

def opening_page():
    """Keep the study's 16-minute evidence distinct from full-game product startup."""
    output=BytesIO()
    body=ParagraphStyle('OpeningBody',fontName='Helvetica',fontSize=10.5,leading=13,spaceAfter=10,textColor='#30312b')
    h=ParagraphStyle('OpeningHeading',parent=body,fontName='Helvetica-Bold',fontSize=12,leading=15,spaceBefore=4,spaceAfter=8)
    title=ParagraphStyle('OpeningTitle',parent=h,fontSize=26,leading=30,spaceAfter=12)
    section=ParagraphStyle('OpeningSection',parent=h,fontSize=18,leading=22,spaceBefore=14,spaceAfter=12)
    small=ParagraphStyle('OpeningSmall',parent=body,fontSize=9,leading=11,spaceAfter=5)
    def chrome(canvas,doc):
        canvas.setFont('Helvetica',8);canvas.setFillColorRGB(.38,.35,.27)
        canvas.drawString(49,766,'COURTSIDE OPTIMIZER  |  MSBC 5680')
        canvas.drawRightString(563,28,'V4  |  December 2026  |  1')
    flow=[Paragraph('COURTSIDE OPTIMIZER',title),Paragraph('<b>Opponent-informed basketball rotation optimization</b><br/>MSBC 5680 - Optimization Modeling - Fall 2026 - Track B',body),Paragraph('Prepared by: '+', '.join(AUTHORS),small),Paragraph('Data snapshot: December 7, 2026 | Application version: V4',small),Paragraph('1. Decision problem and managerial purpose',section)]
    for text in [
      'A basketball coach must decide which five players should be on court at any given time. The coach must maintain ball-handling, shooting and interior coverage while managing availability, rest, playing time and substitution frequency. An attractive next five can leave fewer feasible options later.',
      'Courtside Optimizer supports Colorado basketball preparation through published statistics, coach-defined priorities and mixed-integer linear programming. It supports pregame planning and replanning after actual minutes and play/rest history are recorded. It is intended for coaches and basketball operations analysts.'
    ]:flow.append(Paragraph(text,body))
    flow.append(Paragraph('Decision questions',h))
    for text in ['Which five should play next, and how should remaining minutes be allocated?','How do opponent tendencies, availability and scouting assessments affect the rotation?','What is the trade-off between player preference value and lineup continuity?']:
        flow.append(Paragraph('- '+text,body))
    flow.append(Paragraph('How the decision-support application works',h))
    table=[['Stage','Coaching workflow'],['Scout','Inspect current tendencies, Four Factors, estimated opponent personnel and five-year program history.'],['Configure','Review priorities and set ratings, availability, qualifications, minute caps and play/rest rules.'],['Optimize','Solve the rotation or immediate five with Gurobi; proposed edits require a verified solve.'],['Compare','Inspect the court, timeline, workload, entries, common-reference scores and feasible benchmark.'],['Adapt','Lock/sit players next stint; record actual play and re-solve the remaining horizon. Undo restores history.']]
    cells=[[Paragraph(c,small) for c in row] for row in table]
    grid=Table(cells,colWidths=[90,424]);grid.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),'#ded8c8'),('ROWBACKGROUNDS',(0,1),(-1,-1),['#f2f0e9','#ffffff']),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),5)]));flow.extend([grid,Spacer(1,12)])
    flow.append(Paragraph('The workstation opens all 14 published Colorado players and a full 40-minute regulation plan: twenty two-minute stints and 200 player-minutes. First half and Second half run complete period previews, including pregame second-half projections. Playback never advances actual minutes. Custom and remaining-game planning remain available; actual history changes only after explicit completed-play confirmation.',body))
    flow.append(Paragraph('<b>Principal study finding.</b> The preserved nine-player, 16-minute CSU case uses eight stints and 80 player-minutes. It improves the modeled preference objective by 7.65% over a feasible minutes-balancing benchmark. The study inputs and numerical results remain unchanged; this is preference improvement, not predicted points or wins. The application supports coaching judgment rather than replacing it.',body))
    SimpleDocTemplate(output,pagesize=(612,792),leftMargin=49,rightMargin=49,topMargin=49,bottomMargin=49).build(flow,onFirstPage=chrome,onLaterPages=chrome)
    output.seek(0);assert len(PdfReader(output).pages)==1;output.seek(0)
    return output

def data_page():
    """Clarify the all-player product default without changing historical study data."""
    output=BytesIO()
    body=ParagraphStyle('DataBody',fontName='Helvetica',fontSize=10,leading=12,spaceAfter=7,textColor='#30312b')
    h=ParagraphStyle('DataHeading',parent=body,fontName='Helvetica-Bold',fontSize=11.5,leading=14,spaceAfter=7,spaceBefore=4)
    title=ParagraphStyle('DataTitle',parent=h,fontSize=18,leading=22,spaceAfter=15)
    cell=ParagraphStyle('DataCell',parent=body,fontSize=9.2,leading=11.4,spaceAfter=0)
    def chrome(canvas,doc):
        canvas.setFont('Helvetica',8);canvas.setFillColorRGB(.38,.35,.27)
        canvas.drawString(49,766,'COURTSIDE OPTIMIZER  |  MSBC 5680')
        canvas.drawRightString(563,28,'V4  |  December 2026  |  2')
    rows=[['Dataset','Coverage and purpose'],['Colorado player statistics','Nine games through December 5; 14 published stat rows, 1,800 player-minutes and 222 reconstructed historical stints. The workstation defaults to all 14; the preserved study uses nine players with at least 60 observed minutes.'],['Current opponent panel','12 accepted teams including CU; 170 team-player rows and 115 team-game records (not unique games). Samples contain 8-11 games.'],['Historical scouting','13 program identities; 62 of 65 requested team-seasons from 2021-22 to 2025-26, including 45 with full advanced metrics. Partial 2026-27 appears separately.']]
    table=Table([[Paragraph(c,cell) for c in row] for row in rows],colWidths=[160,354]);table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),'#ded8c8'),('ROWBACKGROUNDS',(0,1),(-1,-1),['#f2f0e9','#ffffff']),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    flow=[Paragraph('2. Data, parameters and assumptions',title),Paragraph('Observed data and validation',h),table,Spacer(1,12)]
    for text in [
      'Official athletics and ESPN supply records. Checks reconcile counting identities, game totals, dates and source hashes. Providence season sources conflict (612 versus 613 field-goal attempts), so disputed totals remain excluded and its verified one-game fallback is retained. Missing historical metrics are not imputed. Personnel and program history are context, not model coefficients.',
      'All 14 published players can be selected by default; the nine-player study filter remains available. Five have fewer than 60 season minutes. Their rating estimates rely strongly on priors, and including them can materially change allocations. Coaches should review ratings, role qualifications and hypothetical minute caps; adding candidates does not establish stronger basketball performance.'
    ]:flow.append(Paragraph(text,body))
    flow.append(Paragraph('Colorado player ratings',h))
    flow.append(Paragraph('Six editable 1-10 ratings represent shooting, creation, ball security, perimeter defense, interior defense and rebounding. Shooting combines adjusted three-point accuracy and volume; creation and rebounding use adjusted per-40-minute rates; security uses an adjusted assists-to-assists-plus-turnovers ratio. Count rates shrink toward pooled CU rates with 100 prior minutes. Shooting accuracy uses 20 prior attempts and security 10 prior assist/turnover events. Anchors and priors are documented modeling assumptions, not fitted predictions.',body))
    flow.append(Paragraph('Both defensive ratings default to 5: public box statistics do not reliably measure complete defensive ability. Optional, explicitly selected event proxies use adjusted steals for perimeter defense and a weighted combination of blocks and defensive rebounds for interior defense. Film-based coaching assessments may replace them; no containment or tactical-assignment rating is inferred.',body))
    flow.append(Paragraph('Opponent-informed strategic weights',h))
    flow.append(Paragraph('The preserved current-season policy maps three-point attempt share to perimeter defense; two-point share to interior defense; forced turnovers per estimated possession to ball security; and offensive rebound share to rebounding. Each mapped weight is:',body))
    flow.append(Paragraph('<b>w = clip[0.75, 1.50](1 + n/(n+5) (observation / peer mean - 1))</b>',body))
    flow.append(Paragraph('n is games observed. The peer mean equally weights other accepted opponents, excluding Colorado and the selected opponent. Shooting and creation weights remain 1. The bounds and five-game shrinkage are coaching assumptions; manual priorities can override them. Possessions average the team and opposing estimates FGA - ORB + TO + 0.475 FTA. Efficiency and pace are unadjusted for schedule strength.',body))
    flow.append(Paragraph('Four Factors use separately labeled display definitions: eFG; TO/(FGA+0.44FTA+TO); ORB/(ORB+opposing DRB); and FTM/FGA. The last differs from existing FTA/FGA attempt generation. These displays do not change frozen optimization inputs or original experiments.',body))
    SimpleDocTemplate(output,pagesize=(612,792),leftMargin=49,rightMargin=49,topMargin=49,bottomMargin=49).build(flow,onFirstPage=chrome,onLaterPages=chrome)
    output.seek(0);assert len(PdfReader(output).pages)==1;output.seek(0)
    return output

def research_page():
    """Revise the managerial/source page; preserve the approved model and experiments."""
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
    # The original formulation's defaults describe the preserved academic study.
    note=BytesIO();canvas=Canvas(note,pagesize=(612,792))
    canvas.setFont('Helvetica',8.5);canvas.setFillColorRGB(.39,.33,.20)
    canvas.drawString(49,105,'Study defaults above: 9 candidates and T=8. Product startup: 14 candidates and T=20 (40 minutes).')
    canvas.drawString(49,93,'L=3, R=1, K=2 and the verified formulation are unchanged; actual minutes remain separate.')
    canvas.save();note.seek(0);source.pages[2].merge_page(PdfReader(note).pages[0])
    writer = PdfWriter()
    writer.add_page(PdfReader(opening_page()).pages[0])
    writer.add_page(PdfReader(data_page()).pages[0])
    for page in source.pages[2:4]:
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
