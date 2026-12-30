"""Draw the three-blue probe directly from the frozen test results."""

import csv
from pathlib import Path

INK, GREY, FAIR, BLUE = "#193440", "#4a6370", "#ae4c27", "#006c92"


def draw():
    with Path(__file__).with_name("learn-norm.csv").open() as source:
        left = {(r["group"], r["job"]): 100*(1-float(r["kept"]))
                for r in csv.DictReader(source) if r["job"].startswith("BBB_")}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 546" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Same three blue cues, different reasons to move</title>',
           '<desc id="desc">With actual feedback, 9.68% of hands leave half by the '
           'third blue when half is correct and 59.38% when blue is needed. Both '
           'control groups respond equally often in the two worlds.</desc>',
           '<rect width="1040" height="546" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{INK}">']

    def text(x, y, label, size=18, weight=400, fill=INK, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{fill}" text-anchor="{anchor}">{label}</text>')

    def bar(x, y, width, height, color):
        svg.append(f'<rect x="{x}" y="{y}" width="{width:.2f}" height="{height}" '
                   f'fill="{color}" rx="3"/>')

    text(37, 49, "Same three blue cues, different reasons to move", 32, 700)
    text(37, 86, "Every hand starts at half. How many leave it by the third blue?", 21)
    for x, key, label in [(327, FAIR, "Half is still right"), (590, BLUE, "Blue is needed")]:
        bar(x, 111, 21, 18, key)
        text(x+31, 127, label, 18, 700, key)
    for tick in range(0, 81, 20):
        x = 326+8*tick
        svg.append(f'<path d="M{x},171 V471" stroke="#ccd8d6" stroke-width="1.5"/>')
        text(x, 161, f"{tick}%", 16, 400, GREY, "middle")
    groups = [("cue_winner", "Cues alone", "Trained without live reports"),
              ("random_bills", "Random reports", "Same overall rate of misses"),
              ("feedback_winner", "Actual reports", "One bit after each decision")]
    for i, (name, title, detail) in enumerate(groups):
        y = 184+105*i
        text(37, y+25, title, 21, 700)
        text(37, y+50, detail, 16, 400, GREY)
        for j, (job, colour) in enumerate([("BBB_fair", FAIR), ("BBB_blue", BLUE)]):
            percent = left[name, job]
            bar(326, y+35*j, percent*8, 26, colour)
            text(round(337+percent*8), y+19+35*j, f"{percent:.2f}%", 17, 700, colour)
    text(37, 516, "The last two rows replay the same learned rules. Only the source of the reports changes.", 18, 400, GREY)
    svg.append("</g></svg>")
    return "\n".join(svg)


if __name__ == "__main__":
    print(draw())
