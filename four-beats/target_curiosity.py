"""Post hoc distinction between deciding when to change and which question to ask."""
import argparse
from multiprocessing import Pool

import numpy as np

import audit_curiosity as audit
import curiosity as game
import evaluate_curiosity as test


def opportunities(p):
    """After exactly three different prompts, one of three alternatives is missing."""
    # Reconstruct completed prompts before each decision. Exclude the current note.
    prior = (p.notes[:, :-1, None] == np.arange(4)).cumsum(axis=1)
    past = np.zeros_like(prior)
    past[:, 1:] = prior[:, :-1]
    past[:, game.W+1:] -= prior[:, :-game.W-1]
    one_gap = (past > 0).sum(axis=2) == 3
    # With exactly one gap, a change away from the missing note necessarily
    # goes to a familiar note. The other changes start from a familiar note.
    choices = p.changes & one_gap & ~p.reverse_offer
    selected = choices & p.offered
    return choices.sum(axis=1), selected.sum(axis=1)


def measure(seed):
    length = 4*game.T if seed in test.LONG_SEEDS else game.T
    w = test.policies(length)[:, 1::2]
    p = game.practice(seed, w)
    # Both players are forced to deviate at precisely their original times,
    # even if a different transcript would now call for different decisions.
    alt = game.practice(seed, w, override=3*p.changes.astype(int))
    np.testing.assert_array_equal(p.changes, alt.changes)
    _, perf = game.perform(seed, alt, game.SLIP, length)
    full = (alt.tables[:len(game.FITS)] == alt.tables[len(game.FITS):]).all(axis=1)

    def paired(x):
        return x.reshape(2, -1).mean(axis=0)
    return np.stack([paired(x) for x in (*opportunities(p), *opportunities(alt))]+[
        paired((perf.sum(axis=1)+alt.hits.sum(axis=1))/(length+game.T)),
        paired(perf.mean(axis=1)), full.astype(float)])


def report(long, boot, workers):
    panel = test.LONG_SEEDS if long else test.SEEDS
    g = audit.load(long)['slipping']
    with Pool(workers) as pool:
        data = np.stack(list(pool.imap(measure, panel)), axis=-1)
    choices, picked, alt_choices, alt_picked, total, performance, full = data
    print('384' if long else '96', 'performance beats')
    for name, n, k in [('learned', choices, picked), ('random notes', alt_choices, alt_picked)]:
        print(name, 'chose the one missing note', int(2*k.sum()), 'of', int(2*n.sum()),
              'rate %', 100*k.sum()/n.sum())
    print('Conditional rate above 1/3 in pp', audit.interval(picked.sum()/choices.sum()-1/3,
          boot.means(picked)/boot.means(choices)-1/3))
    print('Per fit, %', np.round(100*picked.sum(axis=1)/choices.sum(axis=1), 2))
    for k, alt in [('total', total), ('slip', performance), ('full', full)]:
        print(k, 'same times, independent alternative %', 100*alt.mean(),
              'learned advantage in pp', boot.contrast(g[k], alt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    boot = audit.Paired()
    for long in (False, True):
        report(long, boot, args.workers)
