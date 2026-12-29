"""Independent checks for the memory comparison and its information boundary."""
import unittest

import numpy as np

import audit_memory_span as audit
import audit_readiness as ar
import memory_span as ms
import readiness as rd


def action(past, coin):
    hold = [b for a, b in past if not a]
    allow = [b for a, b in past if a]
    if not past:
        return coin < .5
    if not hold or not allow:
        return not allow
    diff = sum(hold)*len(allow) - sum(allow)*len(hold)
    return coin < (.9 if diff > 0 else .1 if diff < 0 else .5)


class SpanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.banks = ar.load(ms.ARCHIVE, ranges=ms.RANGES)

    def test_samples_and_exchange(self):
        seen = set(rd.seeds('main')) | set(rd.seeds('repeat'))
        for name, sample in ms.RANGES.items():
            self.assertTrue(seen.isdisjoint(sample))
            seen.update(sample)
            w = ms.draws(name)
            self.assertTrue((np.sort(w.order, axis=0) == np.arange(len(sample))[:, None]).all())
            self.assertGreaterEqual((w.second-w.first).min(), 160)
        traces = np.arange(6*5*12*4).reshape(6, 5, 12, 4)
        donor = ms.exchange(traces)
        for case in range(6):
            for r in range(12):
                np.testing.assert_array_equal(donor[case, :, r], traces[(case+r)%6, :, (r+1)%12])
        np.testing.assert_array_equal(np.sort(traces.ravel()), np.sort(donor.ravel()))

    def test_scalar_forecast_and_omission(self):
        w = ms.draws('main', 1)
        data = self.banks['main']
        result = ms.replay(data, w, 'HLH')
        future = w.lasting('HLH')[:, 0]
        used = flips = saved = 0
        for fit in range(len(ms.rt.FITS)):
            bills, losses = [], []
            tested = 0
            for t, (i, k) in enumerate(zip(w.order[:, 0], future)):
                histories = [bills, bills[-144:], bills[-48:], bills[-16:]]
                scores = np.sum(losses[-48:], axis=0) if losses else np.zeros(4)
                best = int(np.flatnonzero(scores <= scores.min()+1e-6)[0])
                coin = w.action[t, 0, fit]
                act = int(action(histories[best], coin))
                self.assertEqual(best, result.lengths[t, 0, fit])
                self.assertEqual(act, result.allow[t, 0, fit])
                prediction = []
                for history in histories:
                    values = [b for a, b in history if a == act] or [b for a, b in history]
                    prediction.append(sum(values)/len(values) if values else 0)
                bill, _, errors = data[i, fit, act, k].tolist()
                if best == 0 and 32 <= t-w.second[0] < 64:
                    alt = int(action(bills[w.first[0]:], coin))
                    used += 1
                    flips += int(alt != act)
                    saved += int(data[i, fit, alt, k, 2]) - errors
                tested += errors
                losses.append([(bill-guess)**2 for guess in prediction])
                bills.append((act, bill))
            self.assertAlmostEqual(result.costs['adaptive'][0, fit], 100*tested/(len(data)*rd.TEST))
            np.testing.assert_allclose(result.mse[1:, 0, fit],
                                       np.mean(losses, axis=0)*(100/rd.PRACTICE)**2)
        want = np.array([used, flips, saved/rd.TEST]) * 100/(32*len(ms.rt.FITS))
        np.testing.assert_allclose(audit.omit_first(data, w, 'HLH', result), want)

    def test_hidden_scores_cannot_steer_choice(self):
        data = self.banks['repeat']
        w = ms.draws('repeat', 1)
        result = ms.replay(data, w, 'LHL')
        # Each history occurs only once. Keep just its chosen practice bill per fit.
        masked = np.full_like(data, -999)
        rows = (w.order, np.arange(len(ms.rt.FITS)), result.allow[:, 0].astype(int),
                w.lasting('LHL'), 0)
        masked[rows] = data[rows]
        again = ms.replay(masked, w, 'LHL')
        np.testing.assert_array_equal(result.lengths, again.lengths)
        np.testing.assert_array_equal(result.allow, again.allow)
        np.testing.assert_array_equal(result.mse, again.mse)

    def test_boundary_and_fixed_controls(self):
        data = self.banks['main']
        w = ms.draws('main', 6)
        results = ms.compare(data, w)
        audit.prefix(results, w)
        result = results['LHL']
        for j, length in enumerate(ms.LENGTHS):
            forced = np.full_like(result.lengths, j)
            cost = ms.exchanged_cost(data, w, 'LHL', forced)
            np.testing.assert_array_equal(cost, result.costs[str(length or 'all')])
        np.testing.assert_array_equal(ms.exchanged_cost(data, w, 'LHL', result.lengths),
                                      result.costs['adaptive'])


if __name__ == '__main__':
    unittest.main()
