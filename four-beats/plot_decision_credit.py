"""Draw the paired selection and transfer results, averaging the two schedules."""
import argparse
from pathlib import Path

import numpy as np

import audit_decision_credit as audit
import decision_credit as dc


INK, MUTED, GREEN, RUST = '#172f3c', '#47616a', '#006d60', '#ae4425'


def summary():
    shares, savings = [], []
    for _, records, fixed, live in audit.evaluate(verbose=False):
        selected = [audit.picks(records[:n]) for n in dc.CHECKPOINTS]
        shares.append([(p == dc.LABELS.index('48')).mean(axis=(1, 2)) for p in selected])
        costs = [audit.transfer(fixed, p).mean(axis=(1, 2, 3)) for p in selected]
        costs.append(live.mean(axis=(0, 2, 3)))
        savings.append([forecast-decision for decision, forecast in costs])
    return np.mean(shares, axis=0), 10*np.mean(savings, axis=0)


def draw(shares, saved):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 572" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Choosing a history by decisions or forecasts</title>',
           '<desc id="desc">With practice, the decision score increasingly selects 48 '
           'and the forecast score selects 144. The decision score saves about 0.8 '
           'mistakes per thousand test beats after 96 practice lives, but costs about '
           '0.3 when both scores use only their last 48 bills during play.</desc>',
           '<rect width="1120" height="572" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{INK}">']

    def text(x, y, label, size=16, weight=400, anchor='start', color=INK):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{color}">{label}</text>')

    def rect(x, y, width, height, color):
        svg.append(f'<rect x="{x:.2f}" y="{y}" width="{width:.2f}" height="{height}" fill="{color}"/>')

    text(38, 45, 'Which history should decide?', 30, 700)
    text(38, 80, 'Both scores see the same choices and bills in practice. Each selects a history to use on fresh listeners.', 19)
    text(38, 137, 'How often did each pick 48?', 22, 700)
    text(591, 137, 'Did scoring decisions save mistakes?', 22, 700)
    for x, label, colour in [(38, 'Decision score', GREEN), (239, 'Forecast score', RUST)]:
        rect(x, 158, 20, 13, colour)
        text(x+29, 171, label, 17, 700, color=colour)
    text(591, 171, 'Errors saved per 1,000 unseen beats vs scoring forecasts', 16, color=MUTED)
    rect(557, 119, 1, 359, '#ccd9d6')
    zero = 804
    for i, n in enumerate(dc.CHECKPOINTS):
        yy = 224 + 62*i
        label = '1 life' if n == 1 else f'{n} lives'
        text(38, yy+5, label, 17, 700)
        text(591, yy+5, label, 17, 700)
        for j, colour in enumerate((GREEN, RUST)):
            y = yy-20+23*j
            width = shares[i, j]*322
            rect(130, y, 322, 16, '#e7edea')
            rect(130, y, width, 16, colour)
            text(461, y+14, f'{100*shares[i, j]:.1f}%', 16, 700, color=colour)
    rect(589, 442, 493, 1, '#ccd9d6')
    text(591, 475, 'During play', 16, 700)
    for i, amount in enumerate(saved):
        y = 470 if i == 4 else 224+62*i
        width = abs(amount)*267
        positive = amount >= 0
        colour = GREEN if positive else RUST
        rect(zero if positive else zero-width, y-10, width, 20, colour)
        text(zero+13+max(0, amount*267), y+6, f'{amount:+.2f}'.replace('-', '−'), 17, 700, color=colour)
    rect(zero-1, 200, 2, 286, '#61777b')
    text(zero, 195, '0', 14, anchor='middle', color=MUTED)
    text(38, 473, 'After 96 lives, the forecast score always picked 144.', 16, color=MUTED)
    rect(0, 504, 1120, 68, '#e2f0ed')
    text(38, 532, 'Each practice life contains 672 surprises. During play, the listener starts fresh and judges the last 48 bills.', 17)
    text(38, 555, 'Averages give equal weight to both practice schedules and all six test environments.', 16, color=MUTED)
    return '\n'.join(svg + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    chart = draw(*summary())
    if args.output:
        with args.output.open('x') as out:
            out.write(chart)
    else:
        assert chart == Path(__file__).with_name('decision-credit.svg').read_text()
        print('Chart matches the practice and test archives.')
