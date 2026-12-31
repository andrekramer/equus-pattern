"""Plot both directions of change for the live rule on the ordered cue-run test."""

import csv
from pathlib import Path


def draw(folder=Path(__file__).parent):
    with (folder / "confidence-paths.csv").open() as f:
        data = {(r["order"], int(r["first"])): r for r in csv.DictReader(f)
                if r["fast"] == "run" and r["scenario"] == "ordered"}
    ink, muted, teal, red = "#173746", "#49616a", "#006784", "#a34627"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 686" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">When does Norm trust the shorter memory?</title>',
           '<desc id="desc">The mean cap falls when changes become frequent and rises when '
           'they subside. The two memories disagree more often just after either transition. '
           'Norm follows the shorter recommendation in about 38 percent of disputes.</desc>',
           '<rect width="1080" height="686" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{ink}">']

    def text(x, y, label, size=18, weight=400, color=ink, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}" text-anchor="{anchor}">{label}</text>')

    def path(points, color, width=1, dash=""):
        pattern = f' stroke-dasharray="{dash}"' if dash else ""
        svg.append(f'<path d="{points}" stroke="{color}" stroke-width="{width}" '
                   f'fill="none" stroke-linejoin="round"{pattern}/>')

    text(32, 46, "When does Norm trust the shorter memory?", 32, 700)
    text(32, 81, "A lower cap gives earlier successes less weight. Norm sees no signal at the shaded boundaries.", 20)
    text(32, 126, "Mean cap played", 21, 700)
    text(32, 381, "Share of all jobs", 21, 700)
    for x, label, color, dash in [(360, "Memories disagree", ink, "7 5"),
                                  (646, "Norm prefers the shorter one", red, "")]:
        path(f"M{x},374 h50", color, 4, dash)
        text(x+61, 381, label, 18, 600, color)
    for panel, order in enumerate(("quiet-first", "changeable-first")):
        x0 = 82 + 514*panel
        rows = [data[order, t] for t in range(1, 385, 8)]
        for j in range(3):
            x = x0+150*j
            high = (j == 1) != bool(panel)
            text(x+75, 157, "Changeable" if high else "Quiet", 17, 600, ink, "middle")
            for y, height in [(168, 168), (405, 156)]:
                if high:
                    svg.append(f'<rect x="{x}" y="{y}" width="150" height="{height}" fill="#f6e6da"/>')
                if j:
                    path(f"M{x},{y} v{height}", "#9eabae", 1.2)
        for bottom, height, top, values in [(336, 168, 1.05, (0, .25, .5, .75, 1)),
                                             (561, 156, .5, (0, .1, .2, .3, .4, .5))]:
            for v in values:
                y = round(bottom-height*v/top)
                path(f"M{x0},{y} h450", "#cfd9d8")
                label = f"{v:g}" if bottom == 336 else f"{v:.0%}"
                text(x0-10, y+6, label, 16, 400, muted, "end")
        for field, bottom, scale, color, dash in [("cap", 336, 160, teal, ""),
                                                  ("dispute", 561, 312, ink, "7 5"),
                                                  ("override", 561, 312, red, "")]:
            points = []
            for i, row in enumerate(rows):
                x = x0+(i+.5)*450/48
                y = bottom-scale*float(row[field])
                points.append(f"{x:.1f},{y:.1f}")
            path("M"+" L".join(points), color, 4, dash)
        for j in range(4):
            text(x0+j*150, 588, str(128*j), 16, 400, muted, "middle")
        text(x0+225, 617, "Jobs completed", 17, 600, ink, "middle")
    text(32, 660, "Each point averages eight jobs across 4,096 lives. Preferences are recorded before exploration.",
         18, 400, muted)
    svg.append("</g></svg>")
    return "\n".join(svg)


if __name__ == "__main__":
    print(draw())
