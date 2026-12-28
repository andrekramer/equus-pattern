"""Replay the same two-colour memories with either hand active at the start."""

from collections import defaultdict
from math import fsum

from competition import MID, RED, TICKS, State, block, in_band, readings, stored

INK, MUTED = "#172f3c", "#48606b"
SERIES = (("BR", "Blue + red", "#677582", "7 6"),
          ("BE", "Blue + even", "#00699b", "none"),
          ("RE", "Red + even", "#b03f21", "none"))


def checkpoint():
    law = {State((MID, MID)): 1.0}
    for c in "BR":
        law = block(law, readings(c, "three", 0.90))
    both = {s: w for s, w in law.items() if stored(s.angles) == {"B", "R"}}
    total = fsum(both.values())
    return {s: w / total for s, w in both.items()}


def replay(both, colour):
    """Clear the vote and set the incumbent once. Then resume ordinary learning."""
    law = defaultdict(float)
    for s, w in both.items():
        if colour is not None:
            a = next(i for i, j in enumerate(s.angles) if in_band(RED[j], colour))
            s = State(s.angles, a)
        law[s] += w
    for t in range(TICKS + 1):
        if t:
            law = block(law, readings("E", "three", 0.90), ticks=1)
        yield {key: fsum(w for s, w in law.items() if stored(s.angles) == set(key))
               for key, *_ in SERIES}


def draw():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 600" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Which colour makes way for even odds?</title>',
           '<desc id="desc">Among pairs with both colours present, the active hand '
           'usually changes to even odds. Starting with red active usually preserves '
           'blue. Starting with blue active usually preserves red.</desc>',
           '<rect width="1100" height="600" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{INK}">']

    def text(x, y, label, size=17, weight=400, anchor="start", fill=INK):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}" fill="{fill}">{label}</text>')

    def line(points, color, dash, width=3):
        svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash}" stroke-linejoin="round"/>')

    def mark(key, x, y, color):
        if key == "RE":
            svg.append(f'<rect x="{x-4}" y="{y-4:.2f}" width="8" height="8" fill="{color}"/>')
        elif key == "BE":
            svg.append(f'<circle cx="{x}" cy="{y:.2f}" r="5" fill="{color}"/>')

    text(38, 48, "Which colour makes way for even odds?", 32, 700)
    text(38, 84, "Replay the same pairs that stored both colours. Clear the pending vote and set the active hand once.", 20)
    for i, (key, label, color, dash) in enumerate(SERIES):
        x = 255 + 216*i
        line(f"{x},127 {x+40},127", color, dash)
        mark(key, x+20, 127, color)
        text(x+51, 133, label, 18, 700, fill=color)

    both = checkpoint()
    for panel, (active, title) in enumerate((("R", "Red starts active"), ("B", "Blue starts active"))):
        rows = list(replay(both, active))
        x0, bottom = 93 + 538*panel, 468
        text(x0+180, 183, title, 22, 700, "middle")
        for level in range(0, 101, 25):
            y = bottom - 2.6*level
            line(f"{x0},{y} {x0+360},{y}", "#cfd8d9", "none", 1)
            text(x0-13, y+6, f"{level}%", 16, 400, "end", MUTED)
        for t in range(0, TICKS+1, 2):
            text(x0+30*t, bottom+27, t, 16, 400, "middle", MUTED)
        text(x0+180, 528, "Ticks of even odds", 18, 700, "middle")
        for key, _, color, dash in SERIES:
            points = [(x0+30*t, bottom-260*r[key]) for t, r in enumerate(rows)]
            line(" ".join(f"{x},{y:.2f}" for x, y in points), color, dash)
            for x, y in points:
                mark(key, x, y, color)
            if rows[-1][key] > 0.5:
                text(x0+373, round(points[-1][1])+6, f"{rows[-1][key]:.2%}", 18, 700, fill=color)
    text(38, 576, "Each line shows the share holding that pair of responses. Some hands fall between bands.", 18, fill=MUTED)
    return "\n".join(svg + ["</g>", "</svg>"])


if __name__ == "__main__":
    print(draw())
