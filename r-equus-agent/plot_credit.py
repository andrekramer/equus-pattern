"""Draw the two disagreements in job 27 of the first quiet-first life."""

import numpy as np

from evaluate_credit import (LIVES, SEEDS, TICKS, environments, load_rules, outcomes,
                             player, records, regimes)


def example():
    rng = np.random.default_rng([SEEDS[0], 300])
    data = environments(rng, regimes(LIVES, "quiet-first"))
    rules = load_rules()
    trace = []
    outcomes("run", rules["run", "history"][0], rules["run", "fixed"][0], data,
             trace=trace)
    shape = data[0].shape
    u = rng.random((*shape, 4))
    chosen = player("shared", records(trace, shape)[:1, :27], u[:1, :27])[0, 26]
    answers = np.array([x[26, :3, 0] for x, _, _, _ in trace])
    reports = [y[26, chosen, 0] for _, _, _, y in trace]
    assert chosen == 2 and np.flatnonzero(reports).tolist() == [0, 5]
    assert (answers != answers[:, chosen, None]).argmax(axis=0).tolist() == [5, 6, 0]
    return answers, reports


def draw():
    answers, reports = example()
    ink, muted, teal, rust = "#173746", "#49616a", "#006784", "#9f4425"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 420" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Which caps can still account for the report?</title>',
           '<desc id="desc">All caps hold at the first miss. Cap 0 would reopen at '
           'the second miss on tick 6. Cap 1 would reopen on tick 7. Only cap 2 '
           'accounts for all six passes from tick 7 onwards.</desc>',
           '<rect width="1080" height="420" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{ink}">']

    def text(x, y, label, size=18, weight=400, color=ink, anchor="middle"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}" text-anchor="{anchor}">{label}</text>')

    text(30, 45, "Which caps can still account for the report?", 32, 700, ink, "start")
    text(30, 80, "Norm chose cap 2 before the job. Each row shows the chance of red the hand would issue.",
         20, 400, muted, "start")
    for i, label in enumerate(("Decision", "Cap 0", "Cap 1", "Cap 2  ·  played", "Report")):
        text(30, 133+49*i, label, 18, 700, teal if i == 3 else ink, "start")
    live = np.ones(3, dtype=bool)
    for t in range(TICKS):
        x = 214+72*t
        text(x, 133, t+1, 18, 400, muted)
        match = answers[t] == answers[t, 2]
        for i in np.flatnonzero(live):
            y = 182+49*i
            color = ("#daedf0" if i == 2 else "#ebefec") if match[i] else "#f8e1cf"
            svg.append(f'<rect x="{x-34}" y="{y-28}" width="68" height="42" '
                       f'rx="4" fill="{color}"/>')
            text(x, y, f"{answers[t, i]:.0%}", 19, 700 if i == 2 else 400,
                 (teal if i == 2 else ink) if match[i] else rust)
        live &= match
        text(x, 329, "Miss" if reports[t] else "Pass", 18, 700 if reports[t] else 400,
             rust if reports[t] else muted)
    text(30, 387, "Orange marks the first different answer. After that, Norm stops following that cap.",
         20, 400, ink, "start")
    svg.append("</g></svg>")
    return "\n".join(svg)


if __name__ == "__main__":
    print(draw())
