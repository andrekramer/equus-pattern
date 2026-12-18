"""One dot per pair of frozen exploration rules, averaged over 512 fresh starts."""
import argparse
from pathlib import Path

from audit_explore import load


def figure():
    ink, teal, violet = '#203346', '#006b62', '#8050a5'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 556" role="img" '
           'aria-labelledby="title desc">',
           '<title id="title">Does the timing of exploration matter?</title>',
           '<desc id="desc">Four original and twelve repeat searches. In fourteen of '
           'sixteen, learned rules produced more pairs with perfect predictions from '
           'all sixteen starting positions than randomly timed requests at the same count.</desc>',
           '<rect width="1060" height="556" fill="#fafbf9"/>',
           '<g font-family="system-ui, sans-serif">']

    def label(x, y, value, size=15, color=ink, weight=400, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{value}</text>')

    def line(x1, x2, y1, y2, color, width=1, dash='none'):
        svg.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def y(pct):
        return round(446 - (pct-50)*5.35, 2)

    def dot(x, v, color, radius=6):
        svg.append(f'<circle cx="{x}" cy="{v}" r="{radius}" fill="{color}" stroke="#fafbf9"/>')

    label(28, 38, 'When does a fresh reply help?', 26, weight=650)
    label(28, 67, 'Share of 512 duets in which both players predicted correctly from all 16 starting pairs after practice.', 17)
    dot(36, 98, teal)
    label(52, 103, 'Learned timing', 16, teal, 600)
    dot(236, 98, violet)
    label(252, 103, 'Same requests, shuffled times', 16, violet, 600)
    line(552, 589, 98, 98, ink, 2, '6 4')
    label(599, 103, 'One in eight at random', 16, weight=600)
    for pct in range(50, 101, 10):
        line(78, 1030, y(pct), y(pct), '#d2dcde')
        label(65, y(pct)+5, f'{pct}%', anchor='end')
    line(316, 316, 128, 480, '#afc0c6', 1.5)
    for follow, start, count, name in [(False, 0, 4, 'Initial searches'), (True, 4, 12, 'Fresh searches and new duets')]:
        g = load(follow)
        left, right = 78+59.5*start, 78+59.5*(start+count)
        label((left+right)/2, 149, name, 16, weight=600, anchor='middle')
        base = y(100*g['eighth']['full'].mean())
        line(left+3, right-3, base, base, ink, 1.6, '6 4')
        for i in range(count):
            x = left+59.5*(i+.5)
            learned, shuffled = [100*g[m]['full'][i].mean() for m in ('equal', 'equal_shuffle')]
            line(x-4, x+4, y(shuffled), y(learned), '#a0afb6', 2)
            dot(x-4, y(shuffled), violet)
            dot(x+4, y(learned), teal)
            label(x, 473, i+start+1, anchor='middle')
    label(553, 506, 'Pair of learned rules, in training order', 16, weight=550, anchor='middle')
    label(28, 538, 'Each note counted equally in training. Shuffling preserves each player’s number of requests in each duet.')
    return '\n'.join(svg+['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='create a new SVG instead of verifying the saved chart')
    args = parser.parse_args()
    chart = figure()
    if args.output:
        with args.output.open('x') as out:
            out.write(chart)
    else:
        assert chart == Path(__file__).with_name('explore.svg').read_text()
        print('Verified explore.svg')
