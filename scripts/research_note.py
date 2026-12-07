#!/usr/bin/env python3
"""Standalone two-page PDF technical note. Review artifact, not a full manuscript."""

from pathlib import Path

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate

ROOT = Path("results/research_v1")


def main():
    fonts = Path(matplotlib.get_data_path()) / "fonts/ttf"
    for name, file in [
        ("ResearchSerif", "DejaVuSerif.ttf"),
        ("ResearchSerifBold", "DejaVuSerif-Bold.ttf"),
        ("ResearchSans", "DejaVuSans.ttf"),
    ]:
        pdfmetrics.registerFont(TTFont(name, str(fonts / file)))
    pdfmetrics.registerFontFamily(
        "ResearchSerif",
        normal="ResearchSerif",
        bold="ResearchSerifBold",
        italic="ResearchSerif",
        boldItalic="ResearchSerifBold",
    )
    getSampleStyleSheet()
    body = ParagraphStyle(
        "ResearchBody",
        fontName="ResearchSerif",
        fontSize=9.5,
        leading=12.4,
        spaceAfter=6.5,
        alignment=TA_LEFT,
    )
    title = ParagraphStyle(
        "ResearchTitle", parent=body, fontName="ResearchSerifBold", fontSize=17, leading=20, spaceAfter=7
    )
    heading = ParagraphStyle(
        "ResearchHeading",
        parent=body,
        fontName="ResearchSerifBold",
        fontSize=10.5,
        leading=13,
        spaceBefore=6,
        spaceAfter=4,
    )
    caption = ParagraphStyle(
        "ResearchCaption", parent=body, fontName="ResearchSans", fontSize=7.8, leading=10, spaceAfter=6
    )
    small = ParagraphStyle("ResearchSmall", parent=body, fontSize=8, leading=10, spaceAfter=5)
    equation = ParagraphStyle(
        "ResearchEquation",
        parent=body,
        fontName="ResearchSans",
        fontSize=9,
        leading=13,
        leftIndent=10,
        spaceAfter=7,
    )
    story = []

    def p(text, style=body):
        story.append(Paragraph(text, style))

    def fig(file, width=522):
        path = ROOT / "figures" / file
        w, h = ImageReader(str(path)).getSize()
        story.append(Image(str(path), width=width, height=width * h / w))

    p("Beyond Perfect Auditing: Robustness of Comparative AI Control Evaluations", title)
    p("Preliminary technical note · 6 December 2026 · exploratory post-feasibility study", small)
    p(
        "<b>Question.</b> Which monitor comparisons survive bounded, shared investigation costs and case-dependent audit recognition? We adapt established robustness tools to the released Control Leaderboard estimand. The human quantities are unmeasured: results are conditional guarantees and stress tests, with robustness and fragility equally informative."
    )
    p("Source estimand and empirical foundation", heading)
    p(
        "BashArena provides 600 honest and 600 attack trajectories, 17 monitor configurations and 150 underlying attack tasks with four side variants. Source exclusions leave 591 honest traces and 587 attacks. All 340 released safety values reproduce (maximum error 1.11×10<super>−16</super>); 458,235 score positions reconcile with original monitor logs, preserving missing values. The audit budget is an expected fraction of <i>honest actions</i>, with randomization at score ties. Let C<sub>mi</sub> be the probability of a timely audit and y<sub>i</sub> the recorded attack-success label. The released stationary safety is"
    )
    p(
        "S<sub>m</sub> = Σ<sub>i</sub>C<sub>mi</sub> / [Σ<sub>i</sub>C<sub>mi</sub> + Σ<sub>i</sub>y<sub>i</sub>(1 − C<sub>mi</sub>)].",
        equation,
    )
    p(
        "Caught failed attacks also terminate this game. Replacing S with attack recall would therefore change the primary estimand. All results below retain S and pre-harm timing."
    )
    p("Shared sensitivity analysis", heading)
    p(
        "Costs c<sub>h</sub> are shared across monitors, normalized by Σn<sub>h</sub>c<sub>h</sub>=Σn<sub>h</sub>, and bounded by max(c)/min(c)≤K. Each monitor recalibrates to the same expected human-effort budget on honest actions. A shared task recognition q<sub>g</sub>∈[1−ε,1] replaces C<sub>mi</sub> with q<sub>g(i)</sub>C<sub>mi</sub>. Task sharing links all four variants. Numerical fractional-programming bounds handle the true safety denominator; cost results combine proved marginal guarantees with feasible common-field witnesses. Cost witnesses are <b>upper bounds on breakdown</b>, not certified minima. These are adaptations, not new generic robust-classification methods."
    )
    fig("04_robustness_coverage.png")
    p(
        "<b>Figure 1.</b> All 136 pairs at the 0.5% budget. Teal: every admissible shared field preserves the advantage; orange: a feasible shared reversal; gray: no strict classification (including a tie-only case at ε=1). Cost guarantees are conservative. Parameter axes are hypothetical constraints, not equally severe or empirically calibrated human conditions.",
        caption,
    )
    story.append(PageBreak())
    p("Findings and interpretation", title)
    p(
        "At the primary budget, a recognition floor of 0.9 preserves <b>126/136</b> comparisons; a floor of 0.5 preserves <b>102/136</b> and permits 34 reversals. Cost ratio two gives <b>46 guarantees, 36 reversal witnesses and 54 unresolved pairs</b>. All 16 Watcher advantages survive cost ratio two and recognition floor 0.25 separately; model/inference costs remain unequal."
    )
    p(
        "Fragility concentrates near ties: all 21 gaps below 0.01 reverse under both conditions, versus 13/115 larger gaps under recognition. A 0.0560 gap (Haiku 4.5 versus GPT-5.4 Nano high) has breakdown loss [0.469543, 0.469559]. An analytical recall reference gives the same reversal classification; the nonlinear metric changes exact margins. Restricting expensive tasks to ≤10% of action exposure reduces cost witnesses from 36 to 17."
    )
    fig("06_joint_grid.png", width=490)
    p(
        "<b>Figure 2.</b> Joint sensitivity at evaluated grid points; not sharp interpolated frontiers. Left: Simple Claude Haiku 4.5 versus Simple GPT-5.4 Nano high. Right: Simple versus Strong, both GPT-5.4 Nano none. Gray marks unresolved bounds. Separate robustness need not imply joint robustness. Different pairs may use different adverse fields.",
        caption,
    )
    p("Dependence, external application and interpretation", heading)
    p(
        "The study covers 408 pair-budget comparisons. Bootstrap and subsampling preserve task clusters, variants and monitor pairing, recomputing thresholds and margins. Small-gap orders are unstable; large-gap examples are stable. Resampling ranges are <b>not confidence intervals for breakdown roots or deployments</b>. MonitoringBench adds six monitors and 120 reproduced values, within the same environment family. Its original monitor logs were unavailable; raw-score verification is weaker."
    )
    p(
        "Results assume fixed continuation after missed recognition, successful interception and no attacker adaptation, with stationary independent attempts. Shared task q assumes stable auditability across flagged prefixes; prefix-hazard-floor checks give weaker guarantees. Human cost, recognition and prevalence are unmeasured. Honest-action effort does not identify total workload or usefulness under changed interventions."
    )
    p("Feedback requested and reproducibility", heading)
    p(
        "Does the caught-failed-attempt game match the intended comparison? What auditor evidence supports shared recognition? Which effort constraints and cost brackets are useful? Independent technical review should precede manuscript drafting."
    )
    p(
        '<b>Reproduce.</b> Companion <i>reproducibility_bundle.zip</i> includes code, pinned inputs, tests and README_RESEARCH.md. In Python 3.14 install requirements-lock.txt, then run <font name="ResearchSans">sh scripts/run_research_v1.sh</font>. No model calls. Local review artifact; no public hosting or author endorsement is implied.',
        small,
    )
    p(
        '<b>Primary sources.</b> <link href="https://github.com/linuxarena/control-tower/blob/9d16c68156535867396f658a8834112f0ec32863/docs/safety-curves.md" color="#215C6D">Control Tower safety specification</link>; <link href="https://control-leaderboard.redwoodresearch.org/monitors.json" color="#215C6D">board snapshot</link> (6 Dec 2026; hash in provenance); <link href="https://doi.org/10.1007/s10994-009-5119-5" color="#215C6D">Hand (2009)</link> on comparable costs; <link href="https://doi.org/10.3982/QE1288" color="#215C6D">Masten &amp; Poirier (2020)</link> on breakdown frontiers; <link href="https://arxiv.org/abs/2605.09684" color="#215C6D">Jotautaitė et al. (2026)</link>, MonitoringBench. Full novelty comparison and derivations accompany the code.',
        small,
    )

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D3D7DA"))
        canvas.line(43, 29, 569, 29)
        canvas.setFont("ResearchSans", 7.5)
        canvas.setFillColor(colors.HexColor("#5A636B"))
        canvas.drawString(
            43, 18, "Conditional fixed-trace robustness · human oversight quantities unmeasured"
        )
        canvas.drawRightString(569, 18, str(doc.page))
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(ROOT / "technical_note.pdf"),
        pagesize=(612, 792),
        leftMargin=43,
        rightMargin=43,
        topMargin=34,
        bottomMargin=38,
        title="Beyond Perfect Auditing: preliminary technical note",
        author="Research project; authorship pending researcher review",
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print("Wrote technical_note.pdf")


if __name__ == "__main__":
    main()
