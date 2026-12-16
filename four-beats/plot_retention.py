"""Draw the size and timing of learned retention from an ABA replay."""
import argparse
from pathlib import Path

import numpy as np

import audit_retention as audit
import evaluate_retention as ev
import retention as rt


def replay():
    data = audit.read()
    rules = np.array([f['rule'] for f in rt.read_rules()])
    size, calls = [], []
    for seed in ev.SEEDS:
        history = 'A'*96 + 'B'*96 + 'A'*96
        steps = [(p.idle.sum(axis=1), wake) for p, _, wake in rt.walk(seed, rules, history)]
        idle, wake = (np.stack(a) for a in zip(*steps))
        before = np.vstack((np.zeros(len(rules)), idle[:-1]))
        for j, fit in enumerate(rt.FITS):
            for phase in range(3):
                i = 96*phase
                r = data['ABA', phase+1, 'learned', fit, seed]
                assert before[i:i+96, j].sum() == r['inactive']
                assert wake[i, j] == r['wake']
                assert wake[i+1:i+96, j].sum() == r['later_wakes']
        size.append(idle)
        calls.append(wake)
    return np.mean(size, axis=0), 100*np.mean(calls, axis=(0, 2))


def draw(size, calls):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 580" role="img">',
           '<title>Which teams stay, and when do they play again?</title>',
           '<desc>The number of inactive teams rises after both changes. After one batch '
           'back in the original order, 92 percent of populations promote an inactive team.</desc>',
           '<rect width="1080" height="580" fill="#fcfbf7"/>',
           '<g font-family="Arial, Helvetica, sans-serif" fill="#182c37">']

    def label(x, y, words, size=16, bold=400, align='start'):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" '
                   f'font-weight="{bold}">{words}</text>')

    def line(x, y, end, bottom, color='#d7dedb', width=1):
        svg.append(f'<path d="M{x} {y} L{end} {bottom}" stroke="{color}" stroke-width="{width}"/>')

    label(42, 43, 'Which teams stay, and when do they play again?', 29, 700)
    label(42, 73, 'One batch contains 32 phrases. Only the partner knows when the order changes.', 18)
    for i, name in enumerate(['A    1 2 3 4', 'B    3 4 1 2', 'A returns    1 2 3 4']):
        left = 84 + i*320
        label(left+160, 119, name, 20, 700, 'middle')
        if i:
            line(left, 128, left, 497, '#aebcb7', 1.5)
    label(84, 160, 'Teams kept inactive after each batch', 18, 700)
    label(1044, 160, 'The band spans the four rule means', 16, align='end')
    for tick in range(0, 13, 3):
        y = 321 - tick*11
        label(68, y+5, str(tick), align='end')
        line(84, y, 1044, y)
    x = 84 + (np.arange(288)+.5)*320/96

    def points(y):
        return [f'{pos:.1f},{321-11*value:.1f}' for pos, value in zip(x, y)]

    band = points(size.min(1)) + points(size.max(1))[::-1]
    svg.append(f'<polygon points="{" ".join(band)}" fill="#b0dfd5"/>')
    mean = ' '.join(points(size.mean(1)))
    svg.append(f'<polyline points="{mean}" fill="none" stroke="#007361" stroke-width="3"/>')
    label(84, 362, 'Populations bringing an inactive team back to lead', 18, 700)
    for tick in [0, 50, 100]:
        y = 497-tick
        label(68, y+5, f'{tick}%', align='end')
        line(84, y, 1044, y)
    for i, value in enumerate(calls):
        if value:
            line(x[i], 497, x[i], 497-value, '#b44323', 4)
            if value > 10:
                label(x[i]+12, 502-value, f'{value:.1f}%', 17, 700)
    for i in [1, 48, 96, 144, 192, 240, 288]:
        label(x[i-1], 523, str(i), align='middle')
    label(540, 560, 'Batches played    ·    4 learned rules on 96 paired runs each', 17, 400, 'middle')
    return '\n'.join(svg + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    size, calls = replay()
    assert size.max() <= 12
    chart = draw(size, calls)
    if args.output:
        with args.output.open('x') as out:
            out.write(chart)
    else:
        assert chart == Path(__file__).with_name('retention.svg').read_text()
        print('Chart matches all fixed ABA runs.')
