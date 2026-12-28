"""Plot the two branches of the retention intervention. Write SVG to stdout."""

from discovery import Population, Rule, TICKS, block

INK, GREEN, RUST, MUTED = "#172f3c", "#006d60", "#ae4425", "#47616a"


def trajectory(protected):
    law = {Population(): 1.0}
    points = [(0.0, 0.0)]
    for blue in (True, False, True):
        rule = Rule(protect=protected or blue)
        for _ in range(TICKS):
            law, s = block(law, 1.0, rule, blue, 0.9, ticks=1)
            points.append((s.end_majority, s.end_action))
    return points


def draw():
    keep, expose = trajectory(True), trajectory(False)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 560" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">What survived the red interval?</title>',
           '<desc id="desc">Blue is favoured for twelve ticks, red for twelve and '
           'blue for twelve more. Protection preserves a blue majority in the reserve '
           'even when it is rarely selected. On return, blue actions recover sooner.</desc>',
           '<rect width="1160" height="560" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{INK}">']

    def text(x, y, label, size=16, weight=400, anchor="start", color=INK):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}" fill="{color}">{label}</text>')

    def line(x, y, x2, y2, color="#c7d4d4", width=1, dash="none"):
        svg.append(f'<path d="M{x},{y} L{x2},{y2}" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    text(36, 44, "What survived the red interval?", 31, 700)
    text(1124, 43, "Two local trials per tick  ·  90% reliable cues", 18, 400, "end", MUTED)
    line(38, 81, 84, 81, GREEN, 4)
    text(94, 87, "Protect the idle reserve", 18, 700, color=GREEN)
    line(364, 81, 410, 81, RUST, 4, "8 5")
    text(420, 87, "Allow replacement during red", 18, 700, color=RUST)
    for i, heading in enumerate(("Reserve favours blue", "Selected hand favours blue")):
        left = 92 + i * 568
        text(left, 137, heading, 23, 700)

        def x(t):
            return left + 12.75 * t

        def y(p):
            return 405 - p * 208

        svg.append(f'<rect x="{x(12)}" y="153" width="153" height="252" fill="#f5e8df"/>')
        for t, name in ((6, "Blue"), (18, "Red"), (30, "Blue returns")):
            text(x(t), 178, name, 17, 700, "middle", MUTED)
        for p in (0, 0.25, 0.5, 0.75, 1):
            line(x(0), y(p), x(36), y(p))
            text(left - 12, y(p) + 5, f"{p:.0%}", 15, 400, "end", MUTED)
        for t in range(0, 37, 6):
            text(x(t), 430, t, 15, 400, "middle", MUTED)
        mark = 24 if i == 0 else 26
        line(x(mark), y(0), x(mark), y(1), MUTED, 1.5, "3 4")
        for data, color, dash in ((keep, GREEN, "none"), (expose, RUST, "8 5")):
            pts = " ".join(f"{x(t):.2f},{y(pair[i]):.2f}" for t, pair in enumerate(data))
            svg.append(f'<polyline points="{pts}" fill="none" stroke="{color}" '
                       f'stroke-width="3.5" stroke-linejoin="round" stroke-dasharray="{dash}"/>')
            svg.append(f'<circle cx="{x(mark)}" cy="{y(data[mark][i]):.2f}" r="5.5" '
                       f'fill="{color}" stroke="white" stroke-width="1.5"/>')
        text(x(18), 458, "Decisions since the first switch", 16, 400, "middle", MUTED)
        text(left, 500, ("At the end of red" if i == 0 else "Two ticks after blue returns"), 18)
        text(left, 534, f"{keep[mark][i]:.1%}", 24, 700, color=GREEN)
        text(left + 91, 532, "versus", 17, color=MUTED)
        text(left + 160, 534, f"{expose[mark][i]:.1%}", 24, 700, color=RUST)
    return "\n".join(svg + ["</g>", "</svg>"])


if __name__ == "__main__":
    print(draw())
