"""Inspect the archived fits and independently replay each frozen four-beat listener."""

import json
from pathlib import Path

import numpy as np

import experiment as ex


def stream(kind, params, cues):
    """Direct beat-by-beat replay without response matrices or fitness calls."""
    batch = len(cues)
    answer = []
    if kind in ('delay', 'linear'):
        state = np.zeros((batch, ex.BEATS))
    else:
        theta, rho = np.split(params, 2)
        c, s = rho * np.cos(theta), rho * np.sin(theta)
        u = np.zeros((batch, len(theta)))
        v = np.zeros_like(u)
    for t in range(2 * ex.BEATS):
        cue = cues[:, t] if t < ex.BEATS else np.zeros(batch)
        if kind == 'delay':
            y = (state * params).sum(axis=1)
            state = np.column_stack((cue, state[:, :-1]))
        elif kind == 'linear':
            state = state @ params.reshape(ex.BEATS, ex.BEATS)
            state[:, 0] += cue
            y = state[:, 0].copy()
        else:
            u, v = c*u - s*v + cue[:, None], s*u + c*v
            y = u.mean(axis=1)
        if t >= ex.BEATS:
            answer.append(y)
    return np.stack(answer, axis=1)


def verify(rows):
    expected = {(mode, k, m, seed) for mode in ('payoff', 'echo')
                for k, m in ex.ARMS for seed in ex.SEEDS}
    assert len(rows) == len(expected)
    for r in rows:
        seed, kind = r['seed'], r['kind']
        expected.remove((r['mode'], kind, r['method'], seed))
        p = np.array(r['parameters'])
        x = ex.phrases(np.random.default_rng([seed, 3]), ex.TEST, 2048)
        y = stream(kind, p, x)
        assert np.mean((x > 0) == (y < 0)) == r['accuracy']
        corners = stream(kind, p, ex.SIGNS)
        np.testing.assert_allclose(np.max(abs(corners + ex.SIGNS)), r['worst_echo'],
                                   rtol=1e-10, atol=1e-12)
    print(f'Replayed {len(rows)} frozen leaders.')


def inspect(rows, mode):
    def arm(method):
        return sorted((r for r in rows if r['mode'] == mode and r['kind'] == '2'
                       and r['method'] == method), key=lambda r: r['seed'])

    teams = arm('inertial')
    print('\nTwo rotors,', mode)
    print('Mean checkpoint accuracies:', np.mean([list(r['curve'].values()) for r in teams], axis=0))
    for key in ('perfect_phrases', 'misses', 'interruptions', 'swap', 'erase', 'freeze'):
        print(key, 'mean', np.mean([r[key] for r in teams]))
    print('Median angles:', np.median([r['degrees'] for r in teams], axis=0))
    print('Seeds missing choice criterion:', [r['seed'] for r in teams if not r['choice_pass']])
    for key in ('choice_pass', 'echo_pass'):
        passed = [r for r in teams if r[key]]
        # Compare to the mathematical prediction only AFTER loading frozen fits.
        dev = np.abs(np.array([r['degrees'] for r in passed]) - [45, 135])
        retention = np.array([r['retention'] for r in passed])
        print(key, 'max angle deviation', dev.max(), 'max retention difference',
              abs(retention[:, 0] - retention[:, 1]).max(), 'min retention', retention.min())
    delta = np.array([r['accuracy'] - p['accuracy'] for r, p in zip(teams, arm('plain'))])
    boot = np.random.default_rng(4531).choice(delta, (20000, len(delta))).mean(axis=1)
    print('Inertial minus plain choice accuracy (percentage points):',
          100*delta.mean(), 'paired 95% bootstrap interval', 100*np.quantile(boot, [.025, .975]))
    print('First seed, member responses to a unit pulse:')
    theta, rho = np.split(np.array(teams[0]['parameters']), 2)
    for lag in range(1, 5):
        response = rho**lag * np.cos(theta * lag)
        print(lag, response, response.mean())


if __name__ == '__main__':
    archive = Path(__file__).with_name('runs.jsonl')
    records = [json.loads(line) for line in archive.read_text().splitlines()]
    verify(records)
    ex.summary(records)
    for condition in ('payoff', 'echo'):
        inspect(records, condition)
