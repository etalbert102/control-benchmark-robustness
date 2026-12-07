#!/usr/bin/env python3
"""Build readable versioned reports from Markdown and verified saved results.

No inference or study re-execution. Earlier notes, tables and provenance remain
unchanged. The Markdown files are the canonical text for both PDF outputs.
"""

import hashlib
import html
import json
import re
from pathlib import Path
from urllib.parse import urljoin

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from research_v1.study_v4 import integrity

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/research_v1/technical_report_v3"
STUDY = ROOT / "results/research_v1"
GITHUB = "https://github.com/etalbert102/control-benchmark-robustness/blob/master/"
TEAL = "#187C80"
ORANGE = "#C96D27"
GRAY = "#C8CED4"
INK = "#21313F"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_links(markdown):
    """Check local links, image paths and same-document heading anchors."""
    text = markdown.read_text()
    anchors = set()
    for heading in re.findall(r"^#+ (.+)$", text, flags=re.MULTILINE):
        slug = re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
        anchors.add(slug)
    checked = 0
    for href in re.findall(r"!?\[[^\]]+\]\(([^)]+)\)", text):
        if href.startswith(("https://", "http://")):
            continue  # Prior verified sources; no network availability claim.
        if href.startswith("#"):
            assert href[1:] in anchors, f"Missing heading {href}"
        else:
            assert (markdown.parent / href.split("#")[0]).exists(), f"Missing path {href}"
        checked += 1
    return checked


def saved_claims():
    """Check the result selections behind headline claims before rendering."""
    protected = integrity()
    source = STUDY / "targeting_measurement_v4/tables"
    coverage = pd.read_csv(STUDY / "tables/coverage_summary.csv")
    rows = []
    specs = [
        ("Recognition at least 90%\nEqual costs", "recognition", 0.1, (126, 10, 0)),
        ("Recognition at least 50%\nEqual costs", "recognition", 0.5, (102, 34, 0)),
        ("Cost ratio at most 2\nPerfect recognition", "cost", 2, (46, 36, 54)),
    ]
    for label, mechanism, parameter, expected in specs:
        row = coverage[
            (coverage.budget == 0.005) & (coverage.mechanism == mechanism) & (coverage.parameter == parameter)
        ].iloc[0]
        counts = tuple(int(row[k]) for k in ["robust", "reversal", "unresolved"])
        assert counts == expected
        rows.append(dict(condition=label, preserved=counts[0], reversal=counts[1], unresolved=counts[2]))
    joint = pd.read_csv(STUDY / "exploration_v2/tables/joint_grid.csv")
    joint = joint[(joint.budget == 0.005) & (joint.K == 2) & (joint.epsilon == 0.5)]
    assert len(joint) == 136
    counts = (int((joint.lower > 1e-6).sum()), int((joint.upper < -1e-6).sum()))
    assert counts == (37, 77)
    rows.append(
        dict(
            condition="Both changes together\nRatio 2; recognition ≥50%",
            preserved=37,
            reversal=77,
            unresolved=22,
        )
    )
    outcomes = pd.DataFrame(rows)
    assert (outcomes[["preserved", "reversal", "unresolved"]].sum(axis=1) == 136).all()
    outcomes.to_csv(OUT / "tables/comparison_outcomes.csv", index=False)

    strategy = pd.read_csv(source / "measurement_strategy_comparison.csv")
    assert len(strategy) == 54
    assert (strategy.width_reduction > 0).sum() == 54
    assert (strategy.resolved_gain > 1e-8).sum() == 50
    assert (strategy.resolved_gain.abs() < 1e-8).sum() == 4
    measurement = strategy[(strategy.allocation == "split") & (strategy.parameter_queries == 50)].copy()
    order = {"uniform": 0, "untargeted": 1, "shared_adverse": 2}
    measurement["sort"] = measurement.truth.map(order)
    measurement = measurement.sort_values(["sort", "prior_cost_ratio"]).drop(columns="sort")
    assert len(measurement) == 6
    measurement.to_csv(OUT / "tables/measurement_comparison.csv", index=False)

    shared = pd.read_csv(source / "shared_field_selected_examples.csv")
    assert list(shared.reversals) == [17, 15]
    assert list(shared.larger_gap_reversals) == [7, 9]
    concentration = pd.read_csv(source / "concentration_summary.csv")
    primary = concentration[concentration.budget == 0.005].iloc[0]
    assert primary.support_witness_pairs == primary.support_bounds_meet == 34
    assert primary.median_min_support == 7
    selected = pd.read_csv(STUDY / "structural_v3/tables/selected_margin_examples.csv")
    selected = selected[(selected.family == "recognition") & (selected.budget == 0.005)].iloc[0]
    assert round(100 * selected.reversed_nominal_margin, 2) == 5.60
    assert round(100 * selected.preserved_nominal_margin, 2) == 1.44
    review = json.loads((STUDY / "reports/technical_note_claim_audit.json").read_text())
    example = review["joint_example"]
    assert example["cost_only_lower"] > 0.005
    assert example["recognition_only_lower"] > 0.0104
    assert round(100 * example["joint_feasible_margin"], 2) == -0.34
    validation = json.loads((STUDY / "targeting_measurement_v4/validation.json").read_text())
    assert validation["status"] == "passed"
    assert validation["measurement_intervals_contain_truth"] == 35904
    verified = json.loads((STUDY / "verification_v4/independent_checks.json").read_text())
    assert verified["exact_checks"]["cases"] == 30618
    return (
        outcomes,
        measurement,
        dict(
            status="passed",
            protected_prior_files=protected,
            all_54_measurement_comparisons_checked=True,
            shared_examples_checked=True,
            task_support_and_margin_examples_checked=True,
            previous_note_unchanged=True,
            new_study_execution=False,
            source_analysis_commit="e281800",
        ),
    )


def figures(outcomes, measurement):
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "pdf.fonttype": 42,
        }
    )
    fig, ax = plt.subplots(figsize=(7.17, 2.85))
    fig.subplots_adjust(left=0.355, right=0.975, top=0.98, bottom=0.255)
    left = np.zeros(len(outcomes))
    for key, label, color in [
        ("preserved", "Preserved", TEAL),
        ("reversal", "Reversal possible", ORANGE),
        ("unresolved", "Unresolved", GRAY),
    ]:
        ax.barh(np.arange(len(outcomes)), outcomes[key], left=left, color=color, height=0.62, label=label)
        for i, value in enumerate(outcomes[key]):
            if value:
                ax.text(
                    left[i] + value / 2,
                    i,
                    str(value),
                    ha="center",
                    va="center",
                    fontsize=10.5,
                    color=INK if key == "unresolved" else "white",
                    fontweight="bold",
                )
        left += outcomes[key].to_numpy()
    ax.set_yticks(np.arange(len(outcomes)), outcomes.condition)
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0, pad=10)
    ax.set_xlim(0, 136)
    ax.set_xticks([0, 34, 68, 102, 136])
    ax.set_xlabel("Number of monitor pairs (136 total)", fontsize=10)
    fig.legend(
        loc="lower center",
        ncol=3,
        frameon=False,
        fontsize=9.3,
        handlelength=1.2,
        columnspacing=1.2,
        bbox_to_anchor=(0.5, -0.005),
    )
    for suffix in ["png", "pdf"]:
        fig.savefig(OUT / f"figures/comparison_outcomes.{suffix}", dpi=220)
    plt.close(fig)

    labels = {"uniform": "Uniform", "untargeted": "Untargeted", "shared_adverse": "Selected adverse"}
    y = np.arange(len(measurement))
    fig, ax = plt.subplots(figsize=(7.17, 3.35))
    fig.subplots_adjust(left=0.34, right=0.97, top=0.98, bottom=0.22)
    ax.barh(
        y - 0.18, measurement.random_mean_resolved, height=0.33, color=GRAY, label="Random selection (mean)"
    )
    ax.barh(
        y + 0.18,
        measurement.targeted_resolved,
        height=0.33,
        color=TEAL,
        label="Cases where monitors disagree",
    )
    for pos, random, targeted in zip(
        y, measurement.random_mean_resolved, measurement.targeted_resolved, strict=True
    ):
        ax.text(random + 0.9, pos - 0.18, f"{random:.1f}", va="center", fontsize=9)
        ax.text(targeted + 0.9, pos + 0.18, str(int(targeted)), va="center", fontsize=9)
    ax.set_yticks(
        y, [f"{labels[r.truth]}\nCost ratio bound {r.prior_cost_ratio:g}" for r in measurement.itertuples()]
    )
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0, pad=10, labelsize=9.7)
    ax.set_xlim(0, 76)
    ax.set_xticks([0, 20, 40, 60])
    ax.set_xlabel("Comparisons with a certified ordering (of 136)", fontsize=10)
    fig.legend(
        loc="lower center",
        ncol=2,
        frameon=False,
        fontsize=9,
        handlelength=1.2,
        columnspacing=1.2,
        bbox_to_anchor=(0.5, -0.005),
    )
    for suffix in ["png", "pdf"]:
        fig.savefig(OUT / f"figures/measurement_comparison.{suffix}", dpi=220)
    plt.close(fig)


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r'<font name="ReportMono">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)

    def link(match):
        label, href = match.groups()
        if href.startswith("#"):
            href = urljoin(GITHUB, "docs/technical_report.md") + href
        elif not href.startswith(("https://", "http://")):
            href = urljoin(GITHUB + "docs/", href)
        return f'<link href="{html.escape(href, quote=True)}" color="{TEAL}">{label}</link>'

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)


def styles(note=False):
    size = 10.2 if note else 10.8
    body = ParagraphStyle(
        "body",
        fontName="ReportSans",
        fontSize=size,
        leading=size * 1.39,
        spaceAfter=7,
        textColor=colors.HexColor(INK),
        alignment=TA_LEFT,
    )
    return {
        "body": body,
        "h1": ParagraphStyle(
            "h1",
            parent=body,
            fontName="ReportBold",
            fontSize=23 if not note else 21,
            leading=27,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=body,
            fontName="ReportBold",
            fontSize=16 if not note else 14,
            leading=20,
            spaceBefore=2,
            spaceAfter=10,
        ),
        "h3": ParagraphStyle(
            "h3", parent=body, fontName="ReportBold", fontSize=11.5, leading=15, spaceBefore=6, spaceAfter=5
        ),
        "caption": ParagraphStyle(
            "caption", parent=body, fontSize=9 if not note else 8.8, leading=12, spaceAfter=9
        ),
        "bullet": ParagraphStyle("bullet", parent=body, leftIndent=12, bulletIndent=0, spaceAfter=5),
        "table": ParagraphStyle("table", parent=body, fontSize=9.5, leading=12.7, spaceAfter=0),
        "code": ParagraphStyle(
            "code",
            parent=body,
            fontName="ReportMono",
            fontSize=9,
            leading=12,
            leftIndent=8,
            spaceBefore=4,
            spaceAfter=9,
        ),
    }


def build(markdown, output, expected_pages, note=False):
    st = styles(note)
    story = []
    lines = markdown.read_text().splitlines()
    width = 516
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue
        if line == "<!-- pagebreak -->":
            story.append(PageBreak())
        elif line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            paragraph = Paragraph(inline(line.lstrip("# ")), st[f"h{min(level, 3)}"])
            # Keep headings with the following block, including table and figure starts.
            paragraph.keepWithNext = True
            story.append(paragraph)
        elif line.startswith("!["):
            m = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", line)
            path = (markdown.parent / m.group(2)).resolve()
            w, h = ImageReader(str(path)).getSize()
            story.append(Image(str(path), width=width, height=width * h / w))
            story.append(Spacer(1, 3))
        elif line.startswith("```"):
            code = []
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            story.append(Preformatted("\n".join(code), st["code"]))
        elif line.startswith("|"):
            table = [line]
            while i < len(lines) and lines[i].strip().startswith("|"):
                table.append(lines[i].strip())
                i += 1
            cells = []
            for row in table:
                raw = [c.strip() for c in row.strip("|").split("|")]
                if all(re.fullmatch(r":?-+:?", c) for c in raw):
                    continue
                cells.append([Paragraph(inline(c), st["table"]) for c in raw])
            column_widths = [width * 0.36, width * 0.64] if len(cells[0]) == 2 else None
            t = Table(cells, colWidths=column_widths, repeatRows=1, hAlign="LEFT")
            t.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E7F2F2")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 8),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                        ("TOPPADDING", (0, 0), (-1, -1), 6),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                        ("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.HexColor("#9BAFB5")),
                        ("LINEBELOW", (0, 1), (-1, -1), 0.3, colors.HexColor("#D9E0E4")),
                    ]
                )
            )
            story.extend([t, Spacer(1, 9)])
        elif line.startswith("> "):
            t = Table([[Paragraph(inline(line[2:]), st["body"])]], colWidths=[width])
            t.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EFF5F7")),
                        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#B9CDD3")),
                        ("LEFTPADDING", (0, 0), (-1, -1), 11),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 11),
                        ("TOPPADDING", (0, 0), (-1, -1), 10),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            story.extend([KeepTogether(t), Spacer(1, 9)])
        elif line.startswith("- "):
            story.append(Paragraph(inline(line[2:]), st["bullet"], bulletText="•"))
        else:
            paragraph = [line]
            while i < len(lines) and lines[i].strip():
                paragraph.append(lines[i].strip())
                i += 1
            style = st["caption"] if line.startswith("*Figure") else st["body"]
            story.append(Paragraph(inline(" ".join(paragraph)), style))

    page_count = []

    def footer(canvas, doc):
        page_count.append(doc.page)
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#CFD9DF"))
        canvas.line(48, 33, 564, 33)
        canvas.setFont("ReportSans", 8)
        canvas.setFillColor(colors.HexColor("#586A78"))
        label = "Technical note v3" if note else "Technical report v3"
        canvas.drawString(
            48, 20, f"{label} · 6 December 2026 · conditional results; human quantities unmeasured"
        )
        canvas.drawRightString(564, 20, f"{doc.page} / {expected_pages}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(output),
        pagesize=(612, 792),
        leftMargin=48,
        rightMargin=48,
        topMargin=35,
        bottomMargin=43,
        title="Beyond Perfect Auditing — "
        + ("technical note v3" if note else "plain-language technical report v3"),
        author="Research project; authorship pending researcher review",
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    if max(page_count) != expected_pages:
        raise RuntimeError(f"{output.name}: expected {expected_pages} pages, produced {max(page_count)}")
    return max(page_count)


def main():
    for folder in [OUT, OUT / "tables", OUT / "figures", OUT / "qa"]:
        folder.mkdir(parents=True, exist_ok=True)
    outcomes, measurement, claims = saved_claims()
    figures(outcomes, measurement)
    fonts = Path(matplotlib.get_data_path()) / "fonts/ttf"
    for name, file in [
        ("ReportSans", "DejaVuSans.ttf"),
        ("ReportBold", "DejaVuSans-Bold.ttf"),
        ("ReportItalic", "DejaVuSans-Oblique.ttf"),
        ("ReportMono", "DejaVuSansMono.ttf"),
    ]:
        pdfmetrics.registerFont(TTFont(name, str(fonts / file)))
    pdfmetrics.registerFontFamily(
        "ReportSans", normal="ReportSans", bold="ReportBold", italic="ReportItalic", boldItalic="ReportBold"
    )
    rl_config.invariant = 1
    pages = {}
    for source, output, expected, note in [
        ("technical_report.md", "technical_report.pdf", 8, False),
        ("technical_note_v3.md", "technical_note.pdf", 2, True),
    ]:
        pages[output] = build(ROOT / "docs" / source, OUT / output, expected, note)
    claims["pdf_pages"] = pages
    claims["local_links_checked"] = {
        name: check_links(ROOT / name)
        for name in ["docs/technical_report.md", "docs/technical_note_v3.md", "README_RESEARCH.md"]
    }
    claims["files"] = {
        str(p.relative_to(ROOT)): digest(p)
        for p in sorted(OUT.rglob("*"))
        if p.is_file() and p.name != "report_validation.json" and "qa" not in p.parts
    }
    claims["text_sources"] = {
        name: digest(ROOT / name)
        for name in ["docs/technical_report.md", "docs/technical_note_v3.md", "scripts/technical_report.py"]
    }
    claims["protected_prior_files_rechecked_after_render"] = integrity()
    (OUT / "report_validation.json").write_text(json.dumps(claims, indent=2) + "\n")
    print(json.dumps({k: v for k, v in claims.items() if k not in {"files", "text_sources"}}, indent=2))


if __name__ == "__main__":
    main()
