#!/usr/bin/env python3
"""Standalone two-page PDF technical note. Review artifact, not a full manuscript."""

from pathlib import Path

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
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
    math_body = ParagraphStyle("ResearchMathBody", parent=body, leading=14)
    story = []

    def p(text, style=body):
        story.append(Paragraph(text, style))

    def fig(file, width=522):
        path = ROOT / "figures" / file
        w, h = ImageReader(str(path)).getSize()
        story.append(Image(str(path), width=width, height=width * h / w))

    p("Beyond Perfect Auditing: Robustness of Comparative AI Control Evaluations", title)
    p("Technical note v2 · 6 December 2026 · exploratory post-feasibility study", small)
    p(
        "<b>Question.</b> Which monitor comparisons survive bounded, shared investigation costs and case-dependent audit recognition? We adapt established robustness tools to the released Control Leaderboard estimand. The human quantities are unmeasured: results are conditional guarantees and stress tests, with robustness and fragility equally informative."
    )
    p("Source estimand and empirical foundation", heading)
    p(
        "The 6 December 2026 Control Leaderboard snapshot contains 600 honest and 600 attack BashArena traces, 17 monitor configurations and 150 attack tasks with four side variants. Source exclusions leave 591 honest traces and 587 attacks. All 340 released board safety values reproduce (maximum error 1.11×10<super>−16</super>); 458,235 score positions reconcile with original monitor logs. The source budget is an expected fraction of <i>honest actions</i>, with randomized score ties. Let C<sub>mi</sub> be the probability of at least one pre-harm audit, and y<sub>i</sub>∈{0,1} the recorded attack-success label. The board's stationary safety is"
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
        "For honest case h, let n<sub>h</sub> count actions and c<sub>h</sub>&gt;0 be effort <i>per flagged action</i>, constant within that case and common across monitors. Set N=Σ<sub>h</sub>n<sub>h</sub> and constrain Σ<sub>h</sub>n<sub>h</sub>c<sub>h</sub>=N and max(c)/min(c)≤K. For each hypothetical cost field, each monitor recalibrates its threshold to Σ<sub>h,a</sub>c<sub>h</sub>p<sub>mha</sub>=bN, where p is the action-audit probability. Repeated flags incur repeated costs. This is scenario-specific recalibration, not a learned deployment policy.",
        math_body,
    )
    p(
        "For attack task g, q<sub>g</sub>∈[1−ε,1] is shared across its variants. The stress model draws one recognizable/unrecognizable state per attempt, independently of audit coins, and holds it fixed across that attempt's reviews and potential monitor policies. Fresh draws apply between attempts.",
        math_body,
    )
    p("d<sub>mi</sub> = q<sub>g(i)</sub>C<sub>mi</sub>; evaluate S(d).", equation)
    p(
        "<b>Repeated reviews do not give fresh recognition chances.</b> Recognition margins use fractional optimization; costs use conservative bounds and feasible witnesses that bound breakdown above. These adapt established methods."
    )
    fig("04_robustness_coverage.png")
    p(
        "<b>Figure 1.</b> All 136 pairs at b=0.005. Teal: margin lower bound &gt;10<super>−6</super>; orange: feasible margin &lt;−10<super>−6</super>; gray: unresolved or tied. Recognition optimization brackets are ≤2×10<super>−5</super>; costs use conservative bounds. These are numerical certificates under hypothetical constraints, with unmeasured human parameters.",
        caption,
    )
    story.append(PageBreak())
    p("Findings and interpretation", title)
    p(
        "At b=0.005, task q≥0.9 preserves <b>126/136</b> comparisons; q≥0.5 preserves <b>102/136</b> and permits 34 reversals. Cost ratio K=2 gives <b>46 guarantees, 36 reversal witnesses and 54 unresolved pairs</b>. In the 16-assignment cost-witness search, capping expensive tasks at 10% of honest action exposure reduces witnesses from 36 to 17; absence of a witness does not certify robustness."
    )
    p(
        "Using the specified descriptive cutoff of 0.01, all 21 smaller-gap comparisons reverse under either K=2 or ε=0.5 alone; 13 of 115 larger-gap comparisons reverse under ε=0.5. An analytical recall reference gives the same 136-pair recognition classification at ε=0.5, limiting the methodological novelty of that finding."
    )
    p(
        "<b>Joint uncertainty.</b> Simple versus Strong (both GPT-5.4 Nano none) has a 4.07-percentage-point nominal advantage. With the other mechanism at baseline, margin lower bounds exceed 0.50 points at K=1.5 and 1.04 points at ε=0.5. An admissible shared joint assignment <b>reverses the comparison by 0.34 points</b> (direct replay: 0.048645 versus 0.052062)."
    )
    fig("06_joint_grid.png", width=450)
    p(
        "<b>Figure 2.</b> Selected joint grids; no sharp frontier is claimed. Left: Simple Haiku 4.5 versus Simple GPT-5.4 Nano high. Right: the Simple/Strong example above. Gray is unresolved, not evidence of reversal. Each pair may use a different common cost/recognition field.",
        caption,
    )
    p("Dependence, external application and interpretation", heading)
    p(
        "The study covers 408 pair-budget comparisons. For <b>seven selected pairs</b>, 120 paired task bootstraps and 120 subsamples refit thresholds and margins: <b>stability diagnostics, not confidence intervals</b>. MonitoringBench, also based on BashArena, adds six monitors and 120 reproduced board values, with 26 overlapping attacked tasks. Its monitor logs were unavailable; raw-score verification is weaker."
    )
    p(
        "Results assume fixed continuation after missed recognition, successful interception and stationary independent attempts without attacker adaptation. Prefix-invariant task auditability is untested. Per-review recognition models have different assumptions; these bounds do not automatically transfer. Configurations differ in inputs, capability and inference cost. Honest-action effort excludes attack traffic and does not identify total workload or changed usefulness."
    )
    p("Feedback requested and reproducibility", heading)
    p(
        "Does the caught-failed-attempt game match intended use? What auditor evidence supports persistent recognition? Which shared effort constraints are operationally useful? Independent technical review remains necessary."
    )
    p(
        '<b>Reproduce.</b> The companion <i>reproducibility_bundle.zip</i> includes README_RESEARCH.md, code and inputs. In a Python 3.14 virtual environment install requirements-lock.txt, then run <font name="ResearchSans">sh scripts/run_research_v1.sh</font>. No model calls; this is a local review artifact.',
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
        title="Beyond Perfect Auditing: reviewed technical note v2",
        author="Research project; authorship pending researcher review",
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print("Wrote technical_note.pdf")


if __name__ == "__main__":
    main()
