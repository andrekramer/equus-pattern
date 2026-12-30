"""Draw the horizon comparison from the individual frozen-gate results."""

from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean

INK, GREY, PAPER = "#193440", "#49606a", "#fcfbf7"
BLUE, RUST = "#2184a3", "#ab4323"


def draw():
    groups = defaultdict(list)
    with Path(__file__).with_name("feedback-price.csv").open() as source:
        for row in csv.DictReader(source):
            groups[int(row["last_tick"])].append(row)
    assert sorted(groups) == list(range(2, 13)) and all(len(g) == 64 for g in groups.values())
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 632" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">How long before the first report pays?</title>',
           '<desc id="desc">After two blues the report has zero value through tick 6. '
           'The learned rules initially cost more than always reopening. By tick 12 '
           'they save 0.503 nats of the possible 0.512 compared with always holding '
           'at the second decision.</desc>',
           f'<rect width="1040" height="632" fill="{PAPER}"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{INK}">']

    def text(x, y, label, size=17, weight=400, colour=INK, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{colour}" text-anchor="{anchor}">{label}</text>')

    def y(value):
        return 343 - 315*value

    text(35, 47, "How long before the first report pays?", 32, 700)
    text(35, 82, "After two blues, compare each gate with its best choice without the report.", 21)
    text(35, 123, "Mean saving in nats", 18, 700)
    svg.append(f'<rect x="305" y="108" width="25" height="16" fill="{BLUE}"/>')
    text(341, 122, "Best use of the report", 18, 700, BLUE)
    svg.append(f'<path d="M610 116 h33" stroke="{RUST}" stroke-width="3"/>'
               f'<circle cx="626" cy="116" r="5" fill="{RUST}"/>')
    text(655, 122, "Learned rule", 18, 700, RUST)
    for tick in range(-2, 7, 2):
        y0 = y(tick/10)
        text(105, y0+6, f"{tick/10:.1f}", 17, 400, GREY, "end")
        colour = "#a0b1b3" if tick == 0 else "#d5dfe0"
        svg.append(f'<path d="M121 {y0} H991" stroke="{colour}" stroke-width="1.5"/>')

    points = []
    for tick, rows in sorted(groups.items()):
        x = 166 + 78*(tick-2)
        price = mean(float(r["price"]) for r in rows)
        saved = mean(float(r["saved"]) for r in rows)
        points.append((x, y(saved)))
        svg.append(f'<rect x="{x-20}" y="{y(price):.2f}" width="40" '
                   f'height="{315*price:.2f}" fill="{BLUE}"/>')
        text(x, 450, tick, 18, 700, INK, "middle")
        counts = (sum(float(r["hold_pass"]) < float(r["reopen_pass"]) for r in rows),
                  sum(float(r["hold_miss"]) < float(r["reopen_miss"]) for r in rows),
                  sum(r["common_action"] == "hold" for r in rows))
        for i, count in enumerate(counts):
            top = 508 + 33*i
            fill = ("#edf0ed" if not count else "#b6d9df" if count < 64 else "#17576b")
            svg.append(f'<rect x="{x-38}" y="{top}" width="76" height="31" fill="{fill}"/>')
            text(x, top+22, count, 17, 700, PAPER if count == 64 else INK, "middle")

    line = " ".join(f"{x},{v:.2f}" for x, v in points)
    svg.append(f'<polyline points="{line}" fill="none" stroke="{RUST}" stroke-width="3"/>')
    for x, v in points:
        svg.append(f'<circle cx="{x}" cy="{v:.2f}" r="5.5" fill="{RUST}" '
                   f'stroke="{PAPER}" stroke-width="1.5"/>')
    text(25, 450, "Last tick", 18, 700)
    text(25, 493, "How many of the 64 continuations make holding cheaper at tick 2?", 19, 700)
    for i, label in enumerate(("Pass", "Miss", "Erased")):
        text(25, 530 + 33*i, label, 17, 700, GREY)
    svg.append("</g></svg>")
    return "\n".join(svg)


if __name__ == "__main__":
    print(draw())
