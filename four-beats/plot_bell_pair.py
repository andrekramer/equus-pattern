"""Show the spread of the four learned settings after removing common symmetries."""
import argparse
from math import cos, radians, sin
from pathlib import Path

import numpy as np

import audit_bell_pair as audit
import bell_pair as game


def point(deg, radius):
    t = radians(deg)
    return f'{radius*sin(t):.3f} {-radius*cos(t):.3f}'


def figure(groups):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'viewBox="0 0 1080 480" role="img" aria-labelledby="title desc">',
           '<title id="title">Four local measurement settings found by inertial VSR</title>',
           '<desc id="desc">For display, put Alice’s first setting at the top. With more '
           'shots Alice’s second setting converges to 90 degrees and Bob’s two '
           'settings to plus and minus 45 degrees.</desc>',
           '<rect width="1080" height="480" fill="#fafbf9"/>',
           '<g font-family="system-ui, sans-serif" font-size="16" fill="#203346">',
           '<text x="28" y="37" font-size="25" font-weight="650">Where did the four settings settle?</text>',
           f'<text x="28" y="66">Inertial VSR after {game.ex.GENERATIONS} generations'
           f' · {len(game.SEEDS)} runs per panel · Alice’s first setting aligned to 0° after training</text>',
           '<path d="M28 86H1052 M28 408H1052" stroke="#ccd7d9"/>']
    ideal = [0, 90, 45, -45]
    for i, shots in enumerate(game.SHOTS):
        rows = groups['bell', shots, 'inertial']
        angles = np.array([[float(row[k]) for k in game.LABELS] for row in rows])
        axes = audit.relative(angles)
        error = np.median(np.abs(axes - ideal).max(axis=1))
        title = f'{shots:,} shots' if shots else 'Exact feedback'
        svg.append(f'<g transform="translate({150+260*i} 256)" text-anchor="middle">')
        svg.append(f'<text y="-136" font-weight="650" font-size="19">{title}</text>')
        svg.append('<circle r="86" fill="white" stroke="#cfd8db" stroke-width="1.5"/>')
        svg.append('<path d="M-86 0H86 M0 -86V86" stroke="#dfe6e8" stroke-dasharray="3 4"/>')
        for j, target in enumerate(ideal):
            lo, mid, hi = np.quantile(axes[:, j], [.05, .5, .95])
            color = '#006b66' if j < 2 else '#7949a7'
            label = game.LABELS[j].upper()
            if hi > lo:
                svg.append(f'<path d="M0 0L{point(lo, 86)}A86 86 0 0 1 {point(hi, 86)}Z" '
                           f'fill="{color}" fill-opacity=".23"/>')
            svg.append(f'<path d="M0 0L{point(mid, 86)}" stroke="{color}" stroke-width="3">'
                       f'<title>{label} median {mid:.4f}°</title></path>')
            svg.append(f'<path d="M{point(target, 90)}L{point(target, 97)}" '
                       'stroke="#203346" stroke-width="2"/>')
            svg.append(f'<text transform="translate({point(target, 112)})" y="5" '
                       f'fill="{color}" font-weight="650">{label}</text>')
        svg.append('<circle r="4" fill="#203346"/>')
        svg.append(f'<text y="129" font-weight="650" font-size="21">{error:.3f}°</text></g>')
    svg += ['<text x="28" y="436">Lines show median angles. Shading covers the middle 90% of runs for each setting. Ticks mark the optimum.</text>',
            '<text x="28" y="461">Below each circle is the median of each team’s largest angular error.</text>',
            '</g>', '</svg>', '']
    return '\n'.join(svg)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='write a new SVG, otherwise verify the saved one')
    args = parser.parse_args()
    chart = figure(audit.load())
    if args.output:
        with args.output.open('x') as out:
            out.write(chart)
    else:
        assert Path(__file__).with_name('bell-pair.svg').read_text() == chart
        print('Verified bell-pair.svg')
