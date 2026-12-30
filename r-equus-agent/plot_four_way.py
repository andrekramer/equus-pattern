"""Draw the two primary endpoints directly from the test table."""

import csv
from pathlib import Path


def draw():
    with Path(__file__).with_name("four-way.csv").open() as f:
        rows = {(r["family"], r["phase"]): r for r in csv.DictReader(f)
                if (r["age"], r["start"], r["sample"], r["reset"]) == ("60", "0.5", "all", "intact")}
    ink, muted, blue, rust = "#173746", "#466271", "#006b85", "#a14323"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 524" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Earlier reports protect half and slow recovery</title>',
           '<desc id="desc">With either way of counting cues, keeping the balance of '
           'past reports increases both the fraction staying at half and the wait '
           'for a sustained blue majority.</desc>',
           '<rect width="1080" height="524" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{ink}">']

    def text(x, y, words, size=18, weight=400, color=ink):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}">{words}</text>')

    text(35, 48, "A longer memory protects half and slows recovery", 32, 700)
    text(35, 82, "60 fair decisions, then a blue cue and 11 more decisions on a lasting blue job.", 21)
    text(35, 141, "What Norm keeps", 20, 700)
    text(326, 141, "Stayed at half throughout", 20, 700, blue)
    text(706, 141, "Wait for sustained blue", 20, 700, rust)
    text(326, 166, "Higher is better", 16, 400, muted)
    text(706, 166, "Fewer decisions is better", 16, 400, muted)
    for i, (name, label) in enumerate([("run", "Cue run + latest report"),
                                      ("balance", "Cue run + report balance"),
                                      ("momentum", "Momentum + latest report"),
                                      ("both", "Momentum + report balance")]):
        y = 201 + i*60 + (i//2)*25
        text(35, y+21, label, 19, 700 if i % 2 else 400)
        kept = 100 * float(rows[name, "quiet"]["kept"])
        wait = float(rows[name, "switch"]["delay"])
        for x, color, value, limit, unit in ((326, blue, kept, 50, "%"), (706, rust, wait, 3, "")):
            length = 260 * value/limit
            for width, fill in ((260, "#e7eceb"), (length, color)):
                svg.append(f'<rect x="{x}" y="{y}" width="{width:.2f}" height="27" '
                           f'rx="3" fill="{fill}"/>')
            text(x+273, y+21, f"{value:.2f}{unit}", 19, 700, color)
    svg.append('<path d="M35 306 H1040" stroke="#c3d3d5"/>')
    text(35, 477, "All 65,536 histories per rule family count, including hands that left half early.", 17, 400, muted)
    text(35, 502, "The balance supplements the latest report. A failed recovery counts as 12 decisions.", 17, 400, muted)
    svg.append("</g></svg>")
    return "\n".join(svg)


if __name__ == "__main__":
    print(draw())
