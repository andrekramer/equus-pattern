"""Verify the illustrative intervention and show all eight longer searches."""
import argparse
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import curiosity as game
import evaluate_curiosity as test
import target_curiosity as target


def example():
    seed = 130001
    lane = game.jobs().index((113000, 'slipping'))
    p = game.practice(seed, test.policies(384)[:, lane:lane+1])
    # Bob is the second row. Beat 72 answers the notes at index 71.
    t = 71
    counts = np.bincount(p.notes[1, t-game.W:t], minlength=4)
    np.testing.assert_array_equal(counts, [0, 1, 15, 16])
    assert p.hits[1, t-1] and p.offered[1, t] and p.changes[1, t] and not p.switched[1, t]
    assert p.notes[1, t+1] == 0 and p.notes[0, t+2] == 3
    never = np.full((2, game.T), -1)
    never[1, t] = 0
    default = game.practice(seed, test.policies(384)[:, lane:lane+1], override=never)
    assert default.notes[1, t+1] == 2

    mask = np.zeros_like(p.hits)
    mask[1, t+1] = True
    without = test.reconstruct(seed, p.notes, mask)
    assert tuple(p.tables[1]) == (3, 3, 3, 2) and tuple(without[1]) == (0, 3, 3, 2)
    notes, hits = game.perform(seed, p, game.SLIP, 384)
    assert p.tables[1, notes[0, 21]] == 3 and notes[1, 22] == 0
    assert notes[0, 23] == 3
    counter = without[1, notes[1, :-1]] == notes[0, 1:]
    print('Beat 72, prompt counts', counts, 'Bob with and without the answer:',
          hits[1].sum(), counter.sum())
    return counts, hits[1].sum(), counter.sum()


def figure(counts, live, hidden, rates):
    ink, teal, violet = '#203346', '#006b62', '#7548a4'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1090 488" role="img" '
           'aria-labelledby="title desc">',
           '<title id="title">Bob tries a missing note. How often did others do the same?</title>',
           '<desc id="desc">One example of useful information on the left. On the right '
           'the share of changes that reached the missing note varied across eight searches.</desc>',
           '<rect width="1090" height="488" fill="#fafbf9"/>',
           '<g font-family="system-ui, sans-serif">']

    def label(x, y, value, size=16, color=ink, weight=400, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{value}</text>')

    label(28, 37, 'When a gap in the duet matters', 25, weight=650)
    label(28, 65, '96 beats of practice, then 384 beats with a chance of slipping. Every correct forecast earns one point.')
    svg.append('<path d="M28 84H1060 M514 104V463" stroke="#cbd6d9"/>')
    label(28, 121, 'One useful question', 20, weight=630)
    label(28, 150, 'Bob’s last 32 completed prompts before beat 72')
    for i, count in enumerate(counts):
        y = 186+34*i
        color = teal if i == 0 else ink
        label(28, y+5, f'Note {i}', 16, color, 600)
        svg.append(f'<rect x="102" y="{y-8}" width="304" height="16" rx="3" fill="#e2e9ea"/>')
        svg.append(f'<rect x="102" y="{y-8}" width="{19*count}" height="16" rx="3" fill="#899eae"/>')
        label(441, y+5, count, 16, color, 650, 'end')
    label(28, 335, 'Bob chose 0 over 2. Alice answered 3.', 17, teal, 630)
    label(28, 365, 'On beat 22 of the performance he slipped onto 0.')
    label(28, 391, 'His forecast of 3 on the next beat was right.')
    label(28, 435, f'{live} / 384', 22, teal, 650)
    label(28, 459, 'With the answer', 15)
    label(245, 435, f'{hidden} / 384', 22, violet, 650)
    label(245, 459, 'With that answer hidden', 15)

    label(542, 121, 'Did players favour the missing note?', 20, weight=630)
    label(542, 149, 'Of changes from a familiar note when just one note')
    label(542, 171, 'was missing, what share went to that note?')
    for i, pct in enumerate(rates):
        y = 204+27*i
        color = teal if pct >= 100/3 else violet
        label(542, y+5, f'Fit {i+1}', 15)
        svg.append(f'<rect x="600" y="{y-7}" width="{5*pct:.2f}" height="14" rx="2" fill="{color}"/>')
        label(1045, y+5, f'{pct:.1f}%', 15, color, 600, 'end')
    ref = 600+500/3
    svg.append(f'<path d="M{ref} 189V415" stroke="#152b3a" stroke-width="2" stroke-dasharray="5 3"/>')
    label(542, 439, 'Dashed line shows a random choice among three (33.3%).', 15)
    label(542, 462, 'Pooling all changes gives 31.4%. The example is from fit 4.', 15)
    return '\n'.join(svg+['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--output', type=Path, help='write a new chart instead of verifying')
    args = parser.parse_args()
    with Pool(args.workers) as pool:
        values = np.stack(list(pool.imap(target.measure, test.LONG_SEEDS)), axis=-1)
    choices, picked = values[:2]
    assert round(100*picked.sum()/choices.sum(), 1) == 31.4
    chart = figure(*example(), 100*picked.sum(axis=1)/choices.sum(axis=1))
    if args.output:
        with args.output.open('x') as out:
            out.write(chart)
    else:
        assert chart == Path(__file__).with_name('curiosity.svg').read_text()
        print('Verified curiosity.svg')
