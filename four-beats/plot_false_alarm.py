"""Draw both futures from the archived counts. With no output option, verify the SVG."""
import argparse
from pathlib import Path

import numpy as np

import audit_false_alarm as audit
import switch as sw


INK, GREEN, RUST, MUTED = '#172f3c', '#006d60', '#ae4425', '#47616a'


def draw(main, repeat):
    scores = audit.correct(main)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 600" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">One surprising batch, two possible futures</title>',
           '<desc id="desc">Mean held-out accuracy for the main schedule. Learned recall '
           'immediately helps if A lasts. When B resumes the learned rule recovers from '
           '49 to 91 percent correct after one batch of feedback.</desc>',
           '<rect width="1120" height="600" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{INK}">']

    def text(x, y, label, size=16, weight=400, anchor='start', color=INK):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{color}">{label}</text>')

    def line(x, y, x2, y2, color='#d4dedc', width=1, dash='none'):
        svg.append(f'<path d="M{x},{y} L{x2},{y2}" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    text(40, 46, 'One surprising batch, two possible futures', 30, 700)
    text(40, 78, 'After 96 batches of A and 96 of B, the partner plays A once. What happens next?', 19)
    line(42, 112, 84, 112, GREEN, 4)
    text(96, 118, 'Learned rule', 17, 700, color=GREEN)
    line(264, 112, 310, 112, RUST, 3, '8 5')
    text(322, 118, 'Hold the old leader once', 17, 700, color=RUST)
    text(1080, 118, 'Mean accuracy on held-out phrases', 17, anchor='end', color=MUTED)
    for i, (future, title) in enumerate([('lasting', 'A continues'), ('brief', 'B resumes')]):
        left = 87 + 539*i
        right = left + 451
        text(left, 169, title, 23, 700)
        accuracy = {m: 100 * scores[m, future].mean((0, 1)) / sw.BEAT_COUNT
                    for m in ('learned', 'hold')}
        first, second = accuracy['learned'][:2]
        text(right, 169, f'{first:.1f}% → {second:.1f}% after one batch', 16, 700, 'end', GREEN)

        def x(t):
            return left + (right-left)*t / (len(accuracy['learned'])-1)

        def y(p):
            return 196 + (100-p)*4.05

        for tick in range(40, 101, 10):
            line(left, y(tick), right, y(tick))
            text(left-12, y(tick)+5, f'{tick}%', 15, anchor='end', color=MUTED)
        for tick in (0, 1, 4, 8, 12, 16, 20, 23):
            text(x(tick), 463, tick, 15, anchor='middle', color=MUTED)
        line(x(1), y(100), x(1), y(40), '#869b9f', 1, '3 4')
        for method, color, dash in [('hold', RUST, '8 5'), ('learned', GREEN, 'none')]:
            points = ' '.join(f'{x(t):.2f},{y(p):.2f}' for t, p in enumerate(accuracy[method]))
            svg.append(f'<polyline points="{points}" stroke="{color}" stroke-width="3.5" '
                       f'stroke-dasharray="{dash}" fill="none" stroke-linejoin="round"/>')
            for t in (0, 1, 23):
                svg.append(f'<circle cx="{x(t):.2f}" cy="{y(accuracy[method][t]):.2f}" '
                           f'r="5" fill="{color}" stroke="#fcfbf7" stroke-width="1.5"/>')
    text(560, 498, 'Batches of feedback since the surprise  ·  32 phrases per batch', 18, 400, 'middle')
    svg.append('<rect x="0" y="521" width="1120" height="79" fill="#e2f0ed"/>')
    hits = [audit.distinguish(data, 'learned')[..., 1] for data in (main, repeat)]
    text(40, 553, 'After one batch, both copies favoured the right rhythm', 19, 700)
    text(40, 578, 'Each count covers 64 paired seeds and four frozen rules.', 16, color=MUTED)
    for x0, name, hit in zip((787, 989), ('Main', 'Repeat'), hits):
        text(x0, 553, f'{np.sum(hit)} / {hit.size}', 24, 700, 'middle', GREEN)
        text(x0, 578, name, 16, 400, 'middle', MUTED)
    return '\n'.join(svg + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    chart = draw(audit.load('main'), audit.load('repeat'))
    if args.output:
        with args.output.open('x') as out:
            out.write(chart)
    else:
        assert chart == Path(__file__).with_name('false-alarm.svg').read_text()
        print('Chart matches both schedules.')
