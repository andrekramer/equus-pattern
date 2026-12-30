"""Two views of a lifetime, drawn directly from the saved eight-job means."""

import csv
from pathlib import Path


def draw():
    with Path(__file__).with_name("lifetime-paths.csv").open() as f:
        data = {(r["order"], r["player"], int(r["first"])): float(r["cap"])
                for r in csv.DictReader(f) if r["fast"] == "run" and r["scenario"] == "ordered"}
    ink, muted, teal, rust = "#173746", "#49616a", "#006784", "#9f4425"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 684" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">One Norm can change its mind twice</title>',
           '<desc id="desc">The learner comparing the last 48 bills lowers its cap '
           'when changes become frequent and raises it in quiet spells. Using all '
           'past bills slows the return in both orders.</desc>',
           '<rect width="1080" height="684" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{ink}">']

    def text(x, y, label, size=18, weight=400, color=ink, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}" text-anchor="{anchor}">{label}</text>')

    def line(points, color, width, pattern=""):
        svg.append(f'<path d="{points}" stroke="{color}" stroke-width="{width}" '
                   f'fill="none" stroke-linejoin="round" {pattern}/>')

    text(34, 48, "One Norm can change its mind twice", 34, 700)
    text(34, 84, "A lower cap means less earlier success counts towards keeping the hand still.", 21)
    text(34, 126, "Mean cap", 19, 700)
    series = [("all", rust, 'stroke-dasharray="8 6"'), ("recent48", teal, "")]
    for (player, color, pattern), x, label in zip(series, (522, 790), ("All past jobs", "Last 48 jobs")):
        line(f"M{x},120 h54", color, 4, pattern)
        text(x+66, 126, label, 19, 700, color)
    for i, order in enumerate(("quiet-first", "changeable-first")):
        y = 177 + i*220
        for j in range(3):
            x = 88 + 316*j
            high = (j == 1) != (i == 1)
            if high:
                svg.append(f'<rect x="{x}" y="{y-28}" width="316" height="196" fill="#f7e9df"/>')
            label = "Frequent changes" if high else "Quiet"
            text(x+158, y-8, label, 17, 700, ink, "middle")
            if j:
                line(f"M{x},{y-28} v196", "#849da2", 1.4)
        for level in (.7, .8, .9, 1., 1.1):
            pos = round(y + 420 * (1.1-level))
            line(f"M88,{pos} h948", "#ccd7d7", 1)
            text(72, pos+6, f"{level:.1f}", 16, 400, muted, "end")
        for player, color, pattern in series:
            points = []
            for j in range(48):
                cap = data[order, player, 8*j + 1]
                assert .7 <= cap <= 1.1
                points.append(f"{88+(j+.5)*948/48:.1f},{y+420*(1.1-cap):.1f}")
            line("M"+" L".join(points), color, 4, pattern)
    for job in (0, 64, 128, 192, 256, 320, 384):
        text(88+job*948//384, 591, str(job), 16, 400, muted, "middle")
    text(562, 619, "Jobs completed", 17, 700, ink, "middle")
    text(34, 660, "Each point averages eight jobs across 4,096 lives. Neither learner sees the shaded boundaries.", 18, 400, muted)
    svg.append("</g></svg>")
    return "\n".join(svg)


if __name__ == "__main__":
    print(draw())
