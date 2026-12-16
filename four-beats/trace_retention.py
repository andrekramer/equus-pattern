"""Trace the first returning team and test a control with identical idle counts."""
import copy

import numpy as np

import audit
import audit_retention as ar
import evaluate_retention as ev
import experiment as ex
import retention as rt
import switch as sw


def lottery(pop, counts, rng):
    """Keep exactly the prescribed counts. Sample from all non-parent teams."""
    # All 18 non-parent candidates remain in the scratch array until propose().
    pool = np.arange(rt.PARENTS, rt.TEAMS)
    for j, count in enumerate(counts):
        order = rng.permutation(pool)
        for a in (pop.p, pop.v, pop.last, pop.peak):
            a[j, pool] = a[j, order]
        pop.idle[j] = False
        pop.idle[j, rt.END-count:rt.END] = True


def contains(teams, leader):
    return (teams == leader[:, None]).all(axis=2).any(axis=1)


def trace(seed, rules, data):
    # Interventions are observer-only runs. No data go back to the original search.
    actual = rt.Teams(seed, rules)
    matched = rt.Teams(seed, rules, 'random_time')
    rng = np.random.default_rng([seed, 10])
    train = np.random.default_rng([seed, 1])
    held = ex.phrases(np.random.default_rng([seed, 3]), ex.TEST, sw.TEST_SIZE)
    leaders, idle_during_b = [], []
    for g, order in enumerate('A'*96 + 'B'*96 + 'A'):
        x = ex.phrases(train, ex.TRAIN, ex.BATCH)
        reward = sw.partner(x, order)
        if g == 192:
            # A paired one-step intervention with the incumbent drop erased.
            flat = copy.deepcopy(actual)
            flat.rules[:, 5] = 0.
            _, no_drop = flat.play(x, reward)
        _, called = actual.play(x, reward)
        # A 0/1 probability copies each promotion time exactly, using the same
        # ranking on the alternative set. The learned population is untouched.
        matched.rate = called.astype(float)
        _, replayed = matched.play(x, reward)
        np.testing.assert_array_equal(called, replayed)
        lottery(matched, actual.idle.sum(axis=1), rng)
        np.testing.assert_array_equal(actual.idle, matched.idle)
        if g == 95:
            parents = actual.p[:, :rt.PARENTS].copy()
        if 96 <= g < 192:
            idle_during_b.append(np.where(actual.idle[:, :, None], actual.p, np.nan))
        if g < 192:
            leaders.append(actual.p[:, 0].copy())

    returned = actual.p[:, 0]
    old = np.stack(leaders, axis=1)
    old_a = contains(old[:, :96], returned)
    ever_led = contains(old, returned)
    idle_all = np.all([contains(pool, returned) for pool in idle_during_b], axis=0)
    from_six = contains(parents, returned)
    assert np.all(~called | contains(idle_during_b[-1], returned))

    def score(p):
        # Real-valued, one beat at a time, independent of the training code.
        return np.array([100*np.mean((audit.stream('4', v, held) < 0) == (held > 0)) for v in p])

    score_live, score_lottery = score(returned), score(matched.p[:, 0])
    for j, fit in enumerate(rt.FITS):
        known = data['ABA', 3, 'learned', fit, seed]
        assert (known['first'], known['exact'], known['wake']) == (score_live[j], old_a[j], called[j])
    return dict(called=called, no_drop=no_drop, never_led=called & ~ever_led,
                in_parents=called & from_six, idle_all=called & idle_all,
                accuracy=score_live, lottery=score_lottery)


def change_parents(seed, rules, parents):
    """Keep the frozen coefficients. Change the ordinary breeding pool size."""
    train = np.random.default_rng([seed, 1])
    held = ex.phrases(np.random.default_rng([seed, 3]), ex.TEST, sw.TEST_SIZE)
    pop = rt.Teams(seed, np.vstack((rules, np.zeros(rt.DIM))), parents=parents)
    selected = []
    for g, order in enumerate('A'*96 + 'B'*96 + 'A'*24):
        if g == 192:
            count = pop.idle[:-1].sum(axis=1)
        x = ex.phrases(train, ex.TRAIN, ex.BATCH)
        pop.play(x, sw.partner(x, order))
        if g >= 192:
            selected.append(pop.p[:, 0].copy())
    p = np.array(selected)
    y = held @ ex.response('4', p.reshape(-1, rt.PARAMS))
    choices = ((y < 0) == (held > 0)).mean(axis=(1, 2)).reshape(p.shape[:2])
    return count, 100*choices.mean(axis=0)


if __name__ == '__main__':
    rules = np.array([f['rule'] for f in rt.read_rules()])
    data = ar.read()
    runs = [trace(seed, rules, data) for seed in ev.SEEDS]
    stats = {k: np.array([r[k] for r in runs]) for k in runs[0]}
    for key, values in stats.items():
        print(key, values.sum() if values.dtype == bool else values.mean())
    print('First selection, learned minus matching lottery in points',
          ar.interval((stats['accuracy'] - stats['lottery']).mean(axis=1)))

    for parents in (4, 6, 8):
        results = [change_parents(seed, rules, parents) for seed in ev.SEEDS]
        counts, scores = (np.stack(r) for r in zip(*results))
        if parents == 6:
            np.testing.assert_allclose(scores[:, :-1].mean(1), ar.panel(data)['early'])
            np.testing.assert_allclose(scores[:, -1], ar.panel(data, 'ordinary')['early'])
        print('Active parents', parents, 'idle at return (mean, median)', counts.mean(),
              np.median(counts), 'first 24 learned and ordinary', scores[:, :-1].mean(),
              scores[:, -1].mean(), 'delta', ar.interval(scores[:, :-1].mean(1) - scores[:, -1]))
