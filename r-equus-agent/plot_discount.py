"""Chart of which old credit the run-based winners retained, from the saved rules."""

import csv
from pathlib import Path


def draw():
    with Path(__file__).with_name("discount-rules.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["fast"] == "run" and r["method"] == "separate"]
    ink, muted, teal, orange = "#173746", "#455f6c", "#006d80", "#a14323"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 560" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">What happens to old credit?</title>',
           '<desc id="desc">When changes rose from zero to 75 percent of practice runs, '
           'the number clearing old positive credit after either report rose from 1 to 33. '
           'The number keeping less after a miss than a pass fell from 13 to 9.</desc>',
           '<rect width="1080" height="560" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{ink}">']

    def text(x, y, label, size=18, weight=400, colour=ink):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{colour}">{label}</text>')

    text(38, 48, "What happens to old credit?", 33, 700)
    text(38, 84, "64 winners per practice condition. Each gate counts cue runs and can set two limits.", 20)
    text(38, 145, "Job change", 20, 700)
    text(38, 170, "per practice run", 17, 400, muted)
    text(294, 145, "Keep less after a miss", 20, 700, teal)
    text(294, 170, "Lower limit than after a pass", 17, 400, muted)
    text(688, 145, "Clear after either report", 20, 700, orange)
    text(688, 170, "Both limits set to zero", 17, 400, muted)
    for i, law in enumerate(("0", "25", "50", "75", "balanced")):
        caps = [(int(r["pass_cap"]), int(r["miss_cap"])) for r in rows if r["practice"] == law]
        assert len(caps) == 64
        y = 199 + 54*i + 23*(i == 4)
        text(38, y+21, "50% balanced" if i == 4 else law+"%", 20, 700)
        for x, colour, n in ((294, teal, sum(a > b for a, b in caps)),
                             (688, orange, caps.count((0, 0)))):
            for j in range(64):
                fill = colour if j < n else "#dce4e4"
                svg.append(f'<rect x="{x+9*(j%32)}" y="{y+15*(j//32)}" '
                           f'width="7" height="12" rx="1" fill="{fill}"/>')
            text(x+304, y+21, str(n), 20, 700, colour)
    svg.append('<path d="M38 416 H1040" stroke="#c3d3d5"/>')
    text(38, 510, "Each filled mark counts one rule. Other rules retain equal positive limits or keep more after a miss.", 17, 400, muted)
    text(38, 536, "The balanced test holds the share of each job fixed while half the runs change.", 17, 400, muted)
    svg.append("</g></svg>")
    return "\n".join(svg)


if __name__ == "__main__":
    print(draw())
