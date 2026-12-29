"""Compare a first rise with a return to high odds, aligned at the hidden change."""
import argparse
from pathlib import Path

import numpy as np

import audit_memory_span as audit
import audit_readiness as ar
import memory_span as ms


INK, MUTED = '#172f3c', '#47616a'
LINES = [('Last 16 or 48', '#007365', 'none'),
         ('Last 144', '#4156a0', '10 4'),
         ('All past choices', '#b64925', '3 4')]


def shares(banks, case):
    runs = []
    for schedule, data in banks.items():
        world = ms.draws(schedule)
        trace = ms.replay(data, world, case).lengths
        boundary = world.first if case == 'LHH' else world.second
        # Every replay has at least 160 choices before the next possible boundary.
        values = audit.aligned(trace, boundary, range(-48, 160))
        groups = np.stack([values >= 2, values == 1, values == 0])
        runs.append(groups.reshape(3, 26, -1).mean(axis=2))
    means = np.mean(runs, axis=0)
    np.testing.assert_allclose(means.sum(axis=0), 1.)
    return means


def draw(banks):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 610" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">The same rise, with different histories</title>',
           '<desc id="desc">When the chance of a lasting surprise first rises from 5% to 65%, '
           'short memory becomes most popular, then the last 144 choices. When 65% returns '
           'after a quiet spell, listeners initially turn to the entire history.</desc>',
           '<rect width="1120" height="610" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{INK}">']

    def text(x, y, label, size=16, weight=400, anchor='start', color=INK):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{color}">{label}</text>')

    def line(a, b, c, d, color='#d4dedc', width=1, dash='none'):
        svg.append(f'<path d="M{a},{b} L{c},{d}" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    text(40, 46, 'The same rise, with different histories', 30, 700)
    text(40, 80, 'At zero, the chance that a surprise lasts rises from 5% to 65%. How far back does the listener look?', 19)
    for left, (name, color, dash) in zip((42, 249, 418), LINES):
        line(left, 117, left+45, 117, color, 4, dash)
        text(left+55, 123, name, 18, 700, color=color)
    text(1080, 123, 'Share of choices using each history', 17, anchor='end', color=MUTED)

    for i, (case, heading) in enumerate([('LHH', 'First rise'), ('HLH', 'Return after a quiet spell')]):
        left = 86 + 540*i
        right = left + 452

        def x(t):
            return round(left + (right-left)*(t+48)/208, 2)

        def y(p):
            return round(487 - 264*p, 2)

        text(left, 172, heading, 22, 700)
        text(left, 200, ('5% → 65%' if i == 0 else '65% → 5% → 65%'), 17, color=MUTED)
        svg.append(f'<rect x="{left}" y="223" width="{x(0)-left}" height="264" fill="#e8eeeb"/>')
        for tick in (0, 25, 50, 75, 100):
            yy = y(tick/100)
            line(left, yy, right, yy)
            text(left-10, yy+5, f'{tick}%', 15, anchor='end', color=MUTED)
        for t in (-48, 0, 40, 80, 120, 160):
            text(x(t), 512, str(t).replace('-', '−'), 16, anchor='middle', color=MUTED)
        line(x(0), y(0), x(0), y(1), '#71898f', 1.5, '4 4')
        for series, (_, color, dash) in zip(shares(banks, case), LINES):
            points = ' '.join(f'{x(-44+8*j)},{y(p)}' for j, p in enumerate(series))
            svg.append(f'<polyline points="{points}" stroke="{color}" stroke-width="3.6" '
                       f'stroke-dasharray="{dash}" stroke-linejoin="round" fill="none"/>')

    text(560, 551, 'Surprises before and after the rise', 19, 700, 'middle')
    text(560, 582, 'Each point averages eight consecutive choices across both practice schedules.',
         17, anchor='middle', color=MUTED)
    return '\n'.join(svg + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    chart = draw(ar.load(ms.ARCHIVE, ranges=ms.RANGES))
    if args.output:
        with args.output.open('x') as out:
            out.write(chart)
    else:
        assert chart == Path(__file__).with_name('memory-span.svg').read_text()
        print('Chart matches both samples.')
