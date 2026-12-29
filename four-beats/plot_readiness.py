"""Draw readiness from the blind replays, or verify the archived figure."""
import argparse
from pathlib import Path

import numpy as np

import audit_readiness as audit


INK, GREEN, RUST, MUTED = '#172f3c', '#006d60', '#ae4425', '#47616a'


def draw(banks):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 560" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Readiness when the chance of a lasting change shifts</title>',
           '<desc id="desc">Both sequences alternate between 5 and 65 percent lasting '
           'changes. Using the last 48 bills, the listener adjusts in both directions. '
           'Keeping all bills makes it slower to reverse course.</desc>',
           '<rect width="1120" height="560" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{INK}">']

    def text(x, y, label, size=16, weight=400, anchor='start', color=INK):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{color}">{label}</text>')

    def line(x, y, x2, y2, color='#d4dedc', width=1, dash='none'):
        svg.append(f'<path d="M{x},{y} L{x2},{y2}" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    text(40, 47, 'How often did the listener let the learned rule act?', 30, 700)
    text(40, 83, 'The chance of a lasting change shifted every 128 surprises. Only the listener’s own costs came back.', 19)
    line(41, 118, 84, 118, GREEN, 4)
    text(96, 124, 'Last 48 bills', 18, 700, color=GREEN)
    line(254, 118, 299, 118, RUST, 3, '8 5')
    text(312, 124, 'All bills', 18, 700, color=RUST)
    text(1080, 124, 'Each point averages eight successive surprises and both schedules',
         16, anchor='end', color=MUTED)
    for i, rates in enumerate(audit.CHANGES):
        left = 87 + 540*i
        traces = {name: [] for name in audit.MEMORIES}
        for schedule, data in banks.items():
            choices, _, _ = audit.replay(data, audit.draws(schedule), rates)
            for name, a in choices.items():
                traces[name].append(a.reshape(48, -1).mean(axis=1))

        def y(p):
            return 445 - p*246

        for j, p in enumerate(rates):
            x0 = left + 150*j
            fill = '#dceee9' if p > .5 else '#f1efe7'
            svg.append(f'<rect x="{x0}" y="155" width="150" height="290" fill="{fill}"/>')
            text(x0+75, 182, f'{p:.0%} last', 17, 700, 'middle', GREEN if p > .5 else INK)
        for pct in (0, 25, 50, 75, 100):
            yy = y(pct/100)
            line(left, yy, left+450, yy, '#c8d5d2')
            text(left-10, yy+5, f'{pct}%', 15, anchor='end', color=MUTED)
        for j in range(4):
            xx = left + 150*j
            text(xx, 471, j*audit.BLOCK, 16, anchor='middle', color=MUTED)
            if 0 < j < 3:
                line(xx, y(0), xx, y(1), '#869b9f', 1, '3 4')
        for name, color, dash in [('all', RUST, '8 5'), ('recent', GREEN, 'none')]:
            series = np.mean(traces[name], axis=0)
            points = ' '.join(f'{left+450*(j+.5)/len(series):.2f},{y(p):.2f}'
                              for j, p in enumerate(series))
            svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" '
                       f'stroke-width="3.5" stroke-dasharray="{dash}" stroke-linejoin="round"/>')
            svg.append(f'<circle cx="{left+450*(1-.5/len(series)):.2f}" '
                       f'cy="{y(series[-1]):.2f}" r="4.5" fill="{color}"/>')
    text(560, 510, 'Surprises encountered', 19, 700, 'middle')
    text(560, 539, 'At each surprise the listener could let the learned rule act or hold the previous leader once.',
         17, anchor='middle', color=MUTED)
    return '\n'.join(svg + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    chart = draw(audit.load())
    if args.output:
        with args.output.open('x') as out:
            out.write(chart)
    else:
        assert chart == Path(__file__).with_name('readiness.svg').read_text()
        print('Chart matches the archived histories.')
