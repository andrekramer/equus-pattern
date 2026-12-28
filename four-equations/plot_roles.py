"""Show both hands' joint distribution after one blue block and one red block."""

from collections import defaultdict
from math import sqrt

from roles import MID, orientation, schedule, train

INK, MUTED, GREEN, RUST = "#172f3c", "#47616a", "#006d60", "#ae4425"


def distribution(policy):
    law, _ = list(train(MID, policy, False, 0.9, schedule(2)))[-1]
    grid = defaultdict(float)
    for pair, w in law.items():
        grid[pair.angles] += w
    split = sum(w for pair, w in law.items() if orientation(pair))
    return grid, split


def draw():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 690" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Where did the two hands settle?</title>',
           '<desc id="desc">After twelve ticks of blue and twelve of red, both hands '
           'usually favour red if both train on every cue. Training only the selected '
           'hand gives opposite preferences in 98.81 percent of histories.</desc>',
           '<rect width="1080" height="690" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{INK}">']

    def text(x, y, label, size=16, weight=400, anchor="start", color=INK):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}" fill="{color}">{label}</text>')

    def dot(x, y, p, color):
        svg.append(f'<circle cx="{x}" cy="{y}" r="{36 * sqrt(p):.3f}" fill="{color}"/>')

    text(36, 45, "Where did the two hands settle?", 31, 700)
    text(36, 80, "Both hands start at even odds. They hear 12 ticks of blue, then 12 of red.", 19)
    text(1044, 45, "90% reliable sensor", 17, 400, "end", MUTED)
    for panel, (policy, heading) in enumerate((("compete", "Two trials for the selected hand"),
                                              ("share", "One trial for each hand"))):
        grid, split = distribution(policy)
        cx, cy = 292 + panel * 519, 382
        text(cx, 130, heading, 22, 700, "middle")
        text(cx, 163, f"{split:.2%} with opposite preferences", 19, 700, "middle", GREEN)
        for i in range(9):
            for j in range(9):
                x, y = cx + 42 * (i - MID), cy - 42 * (j - MID)
                opposite = (i - MID) * (j - MID) < 0
                fill = "#e2f0ed" if opposite else "#f5e8df"
                if MID in (i, j):
                    fill = "#edf0f1"
                svg.append(f'<rect x="{x-20.5}" y="{y-20.5}" width="41" height="41" '
                           f'fill="{fill}"/>')
                dot(x, y, grid[i, j], GREEN if opposite else RUST)
        for offset, label in ((-168, "Red"), (0, "Even"), (168, "Blue")):
            text(cx + offset, 595, label, 16, 400, "middle", MUTED)
            text(cx - 200, cy - offset + 5, label, 16, 400, "end", MUTED)
        text(cx, 623, "Hand A", 17, 700, "middle")
        svg.append(f'<text transform="translate({cx-251} {cy}) rotate(-90)" '
                   'text-anchor="middle" font-weight="700" font-size="17">Hand B</text>')
    text(36, 667, "Each cell pairs two angles. Dot area shows probability.", 17, 400, "start", MUTED)
    for x, p in ((679, 0.01), (789, 0.05), (909, 0.20)):
        dot(x, 660, p, INK)
        text(x+25, 666, f"{p:.0%}", 16)
    return "\n".join(svg + ["</g>", "</svg>"])


if __name__ == "__main__":
    print(draw())
