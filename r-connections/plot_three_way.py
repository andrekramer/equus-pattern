"""Render the two comparisons from three-way.csv, using only the standard library."""
import argparse
import csv
from html import escape
from math import log10
from pathlib import Path

INK, MUTED, GRID, PAPER = "#18323e", "#455f69", "#d4dede", "#fcfbf7"
TEAL, ORANGE, BLUE = "#08736e", "#b64922", "#265486"


def draw(folder):
    with (folder/"three-way.csv").open() as src:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(src)]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 632" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">When the evidence cancels</title>',
           '<desc id="desc">All 924 balanced sequences end above the exact 80% red '
           'for the R-rule. The range narrows towards 80% with more turns. Over '
           'all 4,096 sequences, mean route KL roughly quarters per doubling. '
           'Only the shared-prior curve is compared with the local bound.</desc>',
           f'<rect width="1140" height="632" fill="{PAPER}"/>',
           f'<g fill="{INK}" font-family="Arial, Helvetica, sans-serif">']

    def text(x, y, s, size=16, colour=INK, weight=400, align="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{align}" fill="{colour}">{escape(str(s))}</text>')

    def line(x1, y1, x2, y2, colour=GRID, width=1, dash="none"):
        svg.append(f'<path d="M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}" fill="none" '
                   f'stroke="{colour}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def label(x, name, colour, dash="none"):
        line(x, 169, x+26, 169, colour, 3, dash)
        text(x+33, 174, name, 15, colour, 600)

    def xs(start):
        return [start + 66*log10(r["turns"])/log10(2) for r in rows]

    def points(start, key, y):
        return [(x, y(r[key])) for x, r in zip(xs(start), rows)]

    def coords(pairs):
        return " ".join(f"{x:.2f},{y:.2f}" for x, y in pairs)

    def curve(start, key, y, colour, dash="none"):
        pts = points(start, key, y)
        svg.append(f'<polyline points="{coords(pts)}" fill="none" stroke="{colour}" '
                   f'stroke-width="3" stroke-linejoin="round" stroke-dasharray="{dash}"/>')
        if dash == "none":
            for x, v in pts:
                svg.append(f'<circle cx="{x:.2f}" cy="{v:.2f}" r="4.6" fill="{colour}" '
                           f'stroke="{PAPER}" stroke-width="1.4"/>')

    def pct(p):
        return 497 - (p-.80)*18000

    def cost(k):
        return 497 - (log10(k)+10)*48

    text(41, 48, "When the evidence cancels", 32, INK, 700)
    text(41, 81, "Start at 80% red. Each of twelve reports names the correct colour with probability 55%.", 19, MUTED)
    line(41, 100, 1097, 100)
    line(564, 120, 564, 555)
    text(41, 137, "Final red vote  ·  924 balanced histories", 21, INK, 700)
    text(592, 137, "Mean route KL  ·  all 4,096 histories", 21, INK, 700)
    label(42, "R-rule mean", ORANGE)
    svg.append('<rect x="198" y="162" width="25" height="13" fill="#f5d3ba"/>')
    text(232, 174, "Min to max", 15, MUTED)
    label(352, "Chevron & Bayes", TEAL, "6 4")
    label(593, "Carried prior", ORANGE)
    label(749, "Shared prior", BLUE)
    label(896, "Local bound", MUTED, "6 4")

    for i in range(5):
        p = .8 + i*.004
        y = pct(p)
        line(106, y, 520, y)
        text(96, round(y)+5, f"{100*p:.1f}%", 15, MUTED, align="end")
    for i, exponent in enumerate(("⁻¹⁰", "⁻⁹", "⁻⁸", "⁻⁷", "⁻⁶", "⁻⁵", "⁻⁴")):
        y = cost(10**(i-10))
        line(665, y, 1087, y)
        text(654, round(y)+5, "10"+exponent, 16, MUTED, align="end")

    band = points(115, "balanced_min", pct) + points(115, "balanced_max", pct)[::-1]
    svg.append(f'<polygon points="{coords(band)}" fill="#f5d3ba"/>')
    line(106, pct(.8), 520, pct(.8), TEAL, 3, "6 4")
    curve(115, "balanced_mean", pct, ORANGE)
    curve(677, "mean_own_kl", cost, ORANGE)
    curve(677, "mean_bound", cost, MUTED, "6 4")
    curve(677, "mean_common_kl", cost, BLUE)
    for start in (115, 677):
        for x, r in zip(xs(start), rows):
            text(round(x), 522, int(r["turns"]), 16, MUTED, align="middle")
        text(start+198, 551, "R-rule turns per report", 17, INK, 600, "middle")
    line(41, 570, 1097, 570)
    text(41, 596, "Six red and six blue reports cancel exactly in Bayes.", 16, MUTED)
    text(41, 617, "The R-rule keeps its own forecast between reports.", 16, MUTED)
    text(592, 596, "Nats per report on a logarithmic scale. The bound", 16, MUTED)
    text(592, 617, "applies to the shared prior comparison only.", 16, MUTED)
    svg.append("</g></svg>")
    (folder/"three-way.svg").write_text("\n".join(svg)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=Path(__file__).resolve().parent)
    draw(parser.parse_args().dir)
