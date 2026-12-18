"""Verify Alice's equally familiar questions and draw the pre-choice error chart."""
import argparse
from pathlib import Path

import numpy as np

import disagreement as game
import evaluate_disagreement as test
import fork_disagreement as fork
import surprise_disagreement as surprise


def example():
    seed, fit, t = 170035, 154000, 51
    idx = game.FITS.index(fit)*len(game.CONDITIONS)
    w = test.policies()[:, idx:idx+1]
    p = game.practice(seed, w)
    pop = game.Tables(seed, 1)
    for j in range(t):
        expire = None if j < game.W else (p.notes[:, j-game.W], p.notes[::-1, j-game.W+1])
        pop.advance(p.notes[:, j], p.notes[::-1, j+1], expire)
    np.testing.assert_array_equal(pop.counts[0].sum(axis=1), [8]*4)
    votes = np.stack([np.bincount(col, minlength=4) for col in pop.tables[0, :game.VOTERS].T])
    np.testing.assert_array_equal(votes, [[0,0,10,12], [21,0,0,1], [0,0,7,15], [0,22,0,0]])
    np.testing.assert_array_equal(p.votes[0, t], [120,21,105,0])
    assert p.hits[0, t-1] and p.changes[0, t] and not p.exchanged[0, t]
    assert p.usual[0, t] == 2 and p.notes[0, t+1] == 0
    assert pop.tables[0, 0, 0] == p.notes[1, t+2] == 2
    music, correct = game.perform(seed, p, game.SLIP, game.LENGTH)
    result = fork.branch(seed, w, p, music, correct, np.array([0]), np.array([t]))
    assert [result[k][0] for k in ('score','score1','score2','stay','lost')] == [426,427,426,427,0]
    return votes


def figure(votes, rates):
    ink, teal, violet = '#203346', '#006b62', '#7548a4'
    colors = ['#42668e', '#b75925', teal, violet]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 484" role="img" '
           'aria-labelledby="title desc">',
           '<title id="title">When the population disagrees</title>',
           '<desc id="desc">One case with equal exposure to every note. Across the forks '
           'the leading table was wrong more often about the most disputed questions.</desc>',
           '<rect width="1120" height="484" fill="#fafbf9"/>',
           '<g font-family="system-ui, sans-serif">']

    def label(x, y, value, size=16, color=ink, weight=400, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{value}</text>')

    label(28, 40, 'When the population disagrees', 26, weight=650)
    label(28, 68, 'Alice and Bob scored one point per correct forecast. Neither received a count of how often each note had been tried.')
    svg.append('<path d="M28 88H1092 M558 110V457" stroke="#cbd6d9"/>')
    label(28, 124, 'Alice before beat 52', 21, weight=630)
    label(28, 153, 'All four notes had appeared eight times each.')
    label(28, 178, 'Each square is one table’s prediction of Bob’s reply.')
    for i, name in enumerate(('Reply 0', 'Reply 1', 'Reply 2', 'Reply 3')):
        x = 28+123*i
        svg.append(f'<rect x="{x}" y="199" width="14" height="14" rx="2" fill="{colors[i]}"/>')
        label(x+21, 212, name, 15)
    for i, row in enumerate(votes):
        y = 243+37*i
        label(28, y+12, f'Note {i}', 16, ink, 600)
        for k, note in enumerate(np.repeat(np.arange(4), row)):
            svg.append(f'<rect x="{105+16*k}" y="{y}" width="14" height="16" rx="2" fill="{colors[note]}"/>')
        label(534, y+12, ' + '.join(str(n) for n in row if n), 15, ink, 500, 'end')
    label(28, 407, 'She tried 0. Ten tables expected 2 and twelve expected 3.')
    label(28, 433, 'Bob answered 2. Her leader had been right.')
    label(28, 457, 'Hiding that answer cost her no later predictions.', 15, teal, 600)

    label(586, 124, 'Across 114,409 choices', 21, weight=630)
    label(586, 153, 'How often was the leader’s prediction before the')
    label(586, 178, 'choice wrong about the answer on the next beat?')
    for i, (name, v) in enumerate(zip(('Most disputed', 'Uniform choice', 'Actually chosen',
                                      'Least disputed'), rates[[0, 1, 3, 2]])):
        y = 223+43*i
        color = [violet, '#60778c', ink, teal][i]
        label(586, y+6, name, 16)
        svg.append(f'<rect x="728" y="{y-10}" width="{v*800:.2f}" height="20" rx="3" fill="{color}"/>')
        label(1092, y+6, f'{100*v:.2f}%', 16, color, 650, 'end')
    label(586, 407, 'The most disputed questions exposed more mistakes.')
    label(586, 433, 'They gave no clear advantage on the whole duet.', 16, ink, 600)
    label(586, 457, 'Three possible changes per decision. Ties share credit.', 15)
    return '\n'.join(svg+['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--output', type=Path, help='write new chart, otherwise verify')
    args = parser.parse_args()
    chart = figure(example(), surprise.analyse(args.workers))
    if args.output:
        with args.output.open('x') as out:
            out.write(chart)
    else:
        assert chart == Path(__file__).with_name('disagreement.svg').read_text()
        print('Verified disagreement.svg')
