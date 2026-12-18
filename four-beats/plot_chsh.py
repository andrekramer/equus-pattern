"""Plot perfect live-field leaders at the recorded generations."""
import argparse
import csv
from pathlib import Path

import chsh as game
from audit_chsh import score


def figure(rows):
    groups = {m: [r for r in rows if r['field'] == 'live' and r['method'] == m]
              for m in game.METHODS}
    for group in groups.values():
        assert sorted(int(r['seed']) for r in group) == list(game.SEEDS)
    styles = [('random', 'Random challengers', '#905009', '7 4', 0),
              ('plain', 'VSR without momentum', '#6653ae', '3 4', -4),
              ('inertial', 'Inertial VSR', '#006b66', 'none', 4)]

    def x(g):
        return 64 + 620 * (g-1) / (game.ex.GENERATIONS-1)

    def y(count):
        return 358 - 280 * count / len(game.SEEDS)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 428" role="img" '
           'aria-labelledby="title desc">',
           '<title id="title">Perfect pairs with a live one-bit field</title>',
           '<desc id="desc">All searches start with the same teams. By the final '
           'generation fresh random challengers lead both variation methods.</desc>',
           '<rect width="960" height="428" fill="#fafbf9"/>',
           '<g font-family="system-ui, sans-serif" font-size="15" fill="#243546">',
           '<text x="24" y="32" font-size="22" font-weight="650">How many pairs win every time?</text>',
           '<text x="24" y="56">Leaders with a perfect strategy out of 256 paired runs</text>']
    for n in [0, 64, 128, 192, 256]:
        svg.append(f'<path d="M64 {y(n)} H684" stroke="#d5deda"/>')
        svg.append(f'<text x="49" y="{y(n)+5}" text-anchor="end">{n}</text>')
    for g in game.CHECKPOINTS:
        svg.append(f'<text x="{x(g):.1f}" y="381" text-anchor="middle">{g}</text>')
    svg.append('<text x="374" y="411" text-anchor="middle">Generation</text>')
    for method, name, colour, dash, offset in styles:
        counts = [sum(score(r[f'plan{g}'], 'live') == 1 for r in groups[method])
                  for g in game.CHECKPOINTS]
        points = [(x(g), y(n)) for g, n in zip(game.CHECKPOINTS, counts)]
        coords = ' '.join(f'{u:.1f},{v:.1f}' for u, v in points)
        svg.append(f'<polyline points="{coords}" fill="none" stroke="{colour}" '
                   f'stroke-dasharray="{dash}" stroke-width="3" stroke-linecap="round"/>')
        for (u, v), n in zip(points, counts):
            svg.append(f'<circle cx="{u:.1f}" cy="{v:.1f}" r="4" fill="{colour}">'
                       f'<title>{name} · {n}</title></circle>')
        svg.append(f'<text x="699" y="{points[-1][1]+5+offset:.1f}" fill="{colour}" '
                   f'font-weight="600">{counts[-1]}  {name}</text>')
    return '\n'.join(svg + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='write a new figure, otherwise verify the saved one')
    args = parser.parse_args()
    root = Path(__file__).parent
    with (root / 'chsh-runs.csv').open(newline='') as src:
        svg = figure(list(csv.DictReader(src)))
    if args.output:
        with args.output.open('x') as out:
            out.write(svg)
    else:
        assert (root / 'chsh.svg').read_text() == svg
        print('Verified chsh.svg')
