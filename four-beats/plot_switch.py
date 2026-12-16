"""Rebuild the ABA histories, trace exact reuse and draw the early recovery curves."""
import argparse
import csv
from pathlib import Path

import numpy as np

import experiment as ex
import repeat_switch as repeat
import switch as sw


def trajectories(rows):
    curves = {}
    for schedule in ('mixed', 'archive'):
        for method in ('plain', 'inertial'):
            counts = np.zeros((2, sw.LENGTH+1), dtype=int)
            reused = 0
            for seed in repeat.SEEDS:
                record = rows[seed, schedule, method]
                a, b, back = sw.train(seed, '4', schedule, method, 'ABA')
                # Compare all eight numerical parameters, in the original slot order.
                winner = back[3][0]
                if np.any(np.all(a[3] == winner, axis=1)):
                    reused += 1
                    assert any(np.array_equal(winner, saved) for saved in b[5])
                    assert not np.any(np.all(b[4] == winner, axis=1))
                x = ex.phrases(np.random.default_rng([seed, 3]), ex.TEST, sw.TEST_SIZE)
                for i, episode in enumerate((b, back)):
                    _, _, incumbent, leaders, _, _ = episode
                    p = np.vstack((incumbent, leaders))
                    targets = np.roll(x, 2, axis=1) if i == 0 else x
                    correct = (x @ ex.response('4', p) < 0) == (targets > 0)
                    n = correct.sum(axis=(1, 2))
                    if i == 0:
                        assert n[1:25].sum() == int(record['change24'])
                        assert n[-1] == int(record['change96'])
                    else:
                        assert n[0] == int(record['return_before'])
                        assert n[1] == int(record['return_g1'])
                        assert n[1:25].sum() == int(record['return_first24'])
                        assert n[-1] == int(record['return_g96'])
                    counts[i] += n
            values = counts * (100 / (len(repeat.SEEDS)*sw.BEAT_COUNT))
            print(schedule, method, 'exact first-batch recalls:', reused, 'of', len(repeat.SEEDS))
            print('B then A, before feedback and after 1, 8, 24 and 96 batches:')
            print(values[:, [0, 1, 8, 24, 96]].round(2))
            curves[schedule, method] = values
    return curves


def draw(curves):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 500" role="img">',
             '<title>Accuracy after each unannounced change</title>',
             '<desc>The two search momentum settings learn at similar rates. Replaying stored '
             'teams speeds up recovery after the original order returns.</desc>',
             '<rect width="1100" height="500" fill="#fafbf9"/>',
             '<g font-family="Arial, Helvetica, sans-serif" fill="#152838">']

    def label(x, y, words, size=16, weight=400, align='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                     f'text-anchor="{align}">{words}</text>')

    def stroke(x1, y1, x2, y2, color, width=1, dash='none'):
        lines.append(f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" '
                     f'stroke-width="{width}" stroke-dasharray="{dash}"/>')

    legend = [
        ('archive', 'inertial', '#007962', 'none', 635, 'Inertial VSR with six saved winners'),
        ('mixed', 'plain', '#d86a22', 'none', 60, 'VSR without momentum'),
        ('mixed', 'inertial', '#263f91', '6 4', 378, 'Inertial VSR'),
    ]
    label(48, 43, 'How quickly does the population recover?', 29, 700)
    label(48, 73, 'Correct choices on unseen phrases   ·   256 paired runs   ·   Four rotors per team', 18)
    for _, _, color, dash, left, name in legend:
        stroke(left, 109, left+38, 109, color, 4, dash)
        label(left+48, 115, name, 18)
    for i, start in enumerate([90, 625]):
        label(start, 161, ('New order     3  4  1  2', 'Original order returns     1  2  3  4')[i], 21, 700)
        for tick in range(40, 101, 10):
            y = 428 - 4*(tick-40)
            label(start-12, y+5, f'{tick}%', 15, align='end')
            stroke(start, y, start+432, y, '#afbbbf' if tick == 50 else '#dbe2e2')
        for t in range(0, 25, 4):
            label(start+t*18, 452, str(t), 15, align='middle')
        for schedule, method, color, dash, _, _ in legend:
            accuracy = curves[schedule, method][i, :25]
            pts = ' '.join(f'{start+t*18},{428-4*(a-40):.2f}' for t, a in enumerate(accuracy))
            lines.append(f'<polyline points="{pts}" fill="none" stroke="{color}" '
                         f'stroke-width="3.4" stroke-linejoin="round" stroke-dasharray="{dash}"/>')
    label(550, 484, 'Batches scored since the switch  ·  At zero the current leader has no new feedback',
          17, align='middle')
    return '\n'.join(lines + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='create the figure at a new path')
    args = parser.parse_args()
    with Path(__file__).with_name('switch-repeat.csv').open() as source:
        data = {(int(r['seed']), r['schedule'], r['method']): r for r in csv.DictReader(source)}
    svg = draw(trajectories(data))
    if args.output:
        with args.output.open('x') as out:
            out.write(svg)
    else:
        assert svg == Path(__file__).with_name('switch.svg').read_text()
        print('Figure matches the replay.')
