"""Plot pre-feedback orientations by replaying the primary comparison."""
import argparse
from pathlib import Path

import numpy as np

import audit_turn
import turn


def tracking(groups):
    shots, floor, speed = turn.MAIN
    target = np.rad2deg(turn.path(turn.SEEDS[0], speed))
    motion = np.sign(np.diff(target, prepend=0.))
    curves = {'Source': target}
    for method, name in [('inertial', 'Inertial'), ('plain', 'Plain')]:
        fitted = []
        for seed, record in zip(turn.SEEDS, groups[shots, floor, speed, method]):
            path = turn.path(seed, speed)
            settings = turn.train(seed, shots, floor, method, path)
            stats = turn.diagnostics(settings, path)
            np.testing.assert_allclose(record['win'], stats['win'].mean(), atol=1e-14, rtol=0)
            # Reflect odd seeds. Unwrap the fitted angle about the source.
            fitted.append(target - motion * stats['lag'])
        curves[name] = np.mean(fitted, axis=0)
    return curves


def figure(groups, curves):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 494" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Following the hidden rotation of a Bell pair</title>',
           '<desc id="desc">A hidden turn of one degree each generation reverses after '
           '90 steps. Inertia reduces lag in the middle step size condition. The second '
           'panel shows the advantage changes sign with speed and step size.</desc>',
           '<rect width="1120" height="494" fill="#fafbf9"/>',
           '<g font-family="system-ui, sans-serif" font-size="16" fill="#203346">']

    def label(x, y, value, size=16, weight=400, anchor='start', color='#203346'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}" fill="{color}">{value}</text>')

    label(26, 35, 'Can the players follow an unseen turn?', 25, 650)
    label(26, 63, '256 paired runs  ·  4,096 games per team at each generation  ·  Settings scored before new feedback')
    svg.append('<path d="M26 82H1094 M585 102V466" stroke="#ccd7d9"/>')
    label(26, 116, 'Which angle do the settings fit?', 19, 650)
    label(26, 141, '1° turn per generation, 1.09° variation scale', 15)

    def x(t):
        return 65 + 483*t/turn.STEPS

    def y(deg):
        return 404 - 2.15*deg

    for deg in range(0, 91, 30):
        label(53, y(deg)+5, f'{deg}°', 14, anchor='end')
        svg.append(f'<path d="M65 {y(deg)}H548" stroke="#d5deda"/>')
    for t in range(0, turn.STEPS+1, 30):
        label(x(t), 427, str(t), 14, anchor='middle')
    svg.append(f'<path d="M{x(turn.LEG)} 198V404" stroke="#9ca9b1" stroke-dasharray="3 4"/>')
    for index, (name, color, dash) in enumerate([('Source', '#203346', '5 4'),
                                                  ('Inertial', '#006b66', 'none'),
                                                  ('Plain', '#7949a7', 'none')]):
        u = 60 + 155*index
        style = f'stroke="{color}" stroke-width="2.8" stroke-dasharray="{dash}" fill="none"'
        svg.append(f'<path d="M{u} 171h31" {style}/>')
        label(u+41, 176, name, 15, 600, color=color)
        points = ' '.join(f'{x(t):.2f},{y(v):.2f}' for t, v in enumerate(curves[name], 1))
        svg.append(f'<polyline points="{points}" {style} stroke-linejoin="round"/>')
    label(307, 460, 'Generations since motion began', 15, anchor='middle')

    label(611, 116, 'When does momentum help?', 19, 650)
    label(611, 141, 'Expected win rate difference in percentage points', 15)
    label(901, 179, 'Source turn per generation', 15, 600, 'middle')
    label(611, 212, 'Variation', 14, 600)
    label(611, 229, 'scale', 14, 600)
    for j, speed in enumerate(turn.SPEEDS):
        label(757+96*j, 221, f'{speed}°', 16, 600, 'middle')
    for i, (floor, scale) in enumerate(turn.FLOORS.items()):
        v = 238 + 55*i
        degrees = np.rad2deg(turn.bell.BOUNDS[2][0] * scale)
        label(611, v+31, f'{degrees:.2f}°', 16, 600)
        for j, speed in enumerate(turn.SPEEDS):
            u = 711 + 96*j
            a, b = [groups[turn.MAIN[0], floor, speed, m]['win'] for m in ('inertial', 'plain')]
            gain = 100*(a-b).mean()
            fill = '#d6eee8' if gain > 0 else '#ebe2f5'
            ink = '#00645b' if gain > 0 else '#663e91'
            border = ink if (turn.MAIN[0], floor, speed) == turn.MAIN else 'none'
            svg.append(f'<rect x="{u}" y="{v}" width="92" height="51" rx="4" fill="{fill}" '
                       f'stroke="{border}" stroke-width="2"/>')
            label(u+46, v+32, f'{gain:+.3f}'.replace('-', '−'), 16, 600, 'middle', ink)
    label(611, 429, 'Positive favours inertia.', 15, 600, color='#00645b')
    label(811, 429, 'Negative favours plain VSR.', 15, 600, color='#663e91')
    label(611, 460, 'The outlined cell is the comparison on the left.', 15)
    return '\n'.join(svg + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='write a new SVG, otherwise verify the saved one')
    args = parser.parse_args()
    data = audit_turn.load()
    curves = tracking(data)
    result = figure(data, curves)
    if args.output:
        with args.output.open('x') as out:
            out.write(result)
    else:
        assert result == Path(__file__).with_name('turn.svg').read_text()
        print('Verified turn.svg')
    for t in (1, 45, 90, 91, 95, 100, 110, 135, 180):
        print(t, {name: round(float(values[t-1]), 3) for name, values in curves.items()})
