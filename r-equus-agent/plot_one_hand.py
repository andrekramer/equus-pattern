"""Draw the two primary alarm-matched comparisons from the published table."""

import csv
from pathlib import Path

INK, GREY = "#172e3c", "#48616c"
TEAL, RUST = "#006e68", "#aa4422"


def draw():
    with Path(__file__).with_name("one-hand-matches.csv").open() as source:
        data = [row for row in csv.DictReader(source)
                if (row["start"], row["first"], row["budget"]) == ("0.99", "B", "alarm")]

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 588" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">How many blue cues should be enough?</title>',
           '<desc id="desc">With a first blue cue and a 99% red start, the gate reaches '
           'a sustained blue majority sooner at all five matched alarm rates. '
           'Only the two-cue gate also pays less during the switch.</desc>',
           '<rect width="1140" height="588" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{INK}">']

    def text(x, y, label, size=17, weight=400, fill=INK, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{fill}" text-anchor="{anchor}">{label}</text>')

    def line(coords, color, width=1, dash="none"):
        points = " ".join(f"{x:.2f},{y:.2f}" for x, y in coords)
        svg.append(f'<polyline points="{points}" stroke="{color}" stroke-width="{width}" '
                   f'stroke-dasharray="{dash}" fill="none" stroke-linejoin="round"/>')

    def marker(x, y, gate, color):
        if gate:
            svg.append(f'<circle cx="{x}" cy="{y:.2f}" r="5.5" fill="{color}"/>')
        else:
            svg.append(f'<rect x="{x-5}" y="{y-5:.2f}" width="10" height="10" fill="{color}"/>')

    text(35, 46, "How many blue cues should be enough?", 32, 700)
    text(35, 81, "The hand starts at 99% red. Both branches begin with blue. Each comparison allows the same risk of a false alarm.", 19)
    for x, label, gate, color in [(36, "Gated hand", True, TEAL),
                                  (246, "Best flat rules for each measure", False, RUST)]:
        line([(x, 118), (x+50, 118)], color, 3, "none" if gate else "7 5")
        marker(x+25, 118, gate, color)
        text(x+62, 124, label, 18, 700, color)
    text(1096, 124, "Lower is better in both panels", 17, 400, GREY, "end")

    for x0, metric, title, scale in [(93, "delay", "Wait for sustained recovery", 8),
                                     (652, "switch_cost", "Cost of a lasting change", 36)]:
        rows = [r for r in data if r["minimise"] == metric]
        ticks = [x0+106*i for i in range(len(rows))]
        units = "decisions" if metric == "delay" else "nats"
        text(x0, 174, f"{title} ({units})", 22, 700)
        svg.append(f'<rect x="{ticks[1]-31}" y="193" width="62" height="333" fill="#e7f1ec"/>')
        for i in range(5):
            y = 437-i*58
            line([(x0-6, y), (ticks[-1]+6, y)], "#ccd8d6")
            text(x0-16, y+6, i*scale//4, 16, 400, GREY, "end")
        for x, r in zip(ticks, rows):
            risk = 100*float(r["limit"])
            text(x, 472, r["threshold"], 19, 700, INK, "middle")
            text(x, 511, f"{risk:.3g}%", 16, 400, GREY, "middle")
        for field, color, gate in [(metric, RUST, False), ("gate", TEAL, True)]:
            coords = [(x, 437-232*float(r[field])/scale) for x, r in zip(ticks, rows)]
            line(coords, color, 3.5, "none" if gate else "7 5")
            for x, y in coords:
                marker(x, y, gate, color)
            x, y = coords[1]
            above = (metric == "delay") != gate
            text(x, round(y)+(-15 if above else 27), f'{float(rows[1][field]):.2f}',
                 17, 700, color, "middle")
    text(570, 562, "Each column shows the required run of blue cues and the resulting false-alarm risk.", 18, 400, GREY, "middle")
    svg.append("</g></svg>")
    return "\n".join(svg)


if __name__ == "__main__":
    print(draw())
