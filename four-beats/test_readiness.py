"""Check payoff reconstruction, the price comparison and the information boundary."""
import unittest

import numpy as np

import audit_readiness as audit
import experiment as ex
import false_alarm as fa
import readiness as rd
import retention as rt
import switch as sw


class ReadinessTests(unittest.TestCase):
    def test_log_is_passive_and_bills_count_real_errors(self):
        seed, lengths = 270000, (12, 10)
        log = {}
        logged = fa.fork(seed, fa.rules(), lengths, payoff_log=log)
        original = fa.fork(seed, fa.rules(), lengths)
        train = np.random.default_rng([seed, 1])
        for _ in range(sum(lengths) + 1):
            ex.phrases(train, ex.TRAIN, ex.BATCH)
        batches = [ex.phrases(train, ex.TRAIN, ex.BATCH) for _ in range(fa.HORIZON)]
        for arm, (leaders, events) in logged.items():
            np.testing.assert_array_equal(leaders, original[arm][0])
            np.testing.assert_array_equal(events, original[arm][1])
            order = sw.ORDERS['A' if arm[1] == 'lasting' else 'B']
            errors = []
            for x, leader in zip(batches, leaders):
                enter = x @ ex.response('4', leader) < 0
                errors.append((enter != (x[:, order] > 0)).sum(axis=(1, 2)))
            np.testing.assert_array_equal(errors, (1-log[arm])*rt.SCALE)
            np.testing.assert_array_equal(np.sum(errors, axis=0), rd.practice_errors(log[arm]))

    def test_paired_prices(self):
        effects = np.array([-2., 6.])
        for price, p in zip(audit.PRICES, (.25, .40, 1/7)):
            self.assertAlmostEqual(audit.crossing(effects, price), p)
            self.assertAlmostEqual(audit.saving(effects, p, price), 0)
            self.assertLess(audit.saving(effects, p-.01, price), 0)
            self.assertGreater(audit.saving(effects, p+.01, price), 0)

    def test_seeds_and_permutations(self):
        used = set(fa.seeds('main')) | set(fa.seeds('repeat'))
        for schedule in rd.START:
            self.assertTrue(used.isdisjoint(rd.seeds(schedule)))
            used.update(rd.seeds(schedule))
            order, _, _ = audit.draws(schedule)
            self.assertTrue((np.sort(order, axis=0) == np.arange(rd.SIZE)[:, None]).all())

    def test_one_stream_against_chosen_bills_only(self):
        bank = audit.load()['main']
        randoms = tuple(x[:, :1] for x in audit.draws('main'))
        order, future, coins = randoms
        rates = audit.CHANGES[0]
        prices = (2, 1)
        choices, costs, _ = audit.replay(bank, randoms, rates, prices)
        for name, window in audit.MEMORIES.items():
            past, test = [], 0
            for t, i in enumerate(order[:, 0]):
                # Scalar reference. Only earlier bills are available here.
                observed = past if window is None else past[-window:]
                hold = [b for a, b in observed if not a]
                allow = [b for a, b in observed if a]
                if not observed:
                    chance = .5
                elif not hold or not allow:
                    chance = float(not allow)
                else:
                    diff = np.mean(hold) - np.mean(allow)
                    chance = .9 if diff > 0 else .1 if diff < 0 else .5
                act = int(coins[t, 0, 0] < chance)
                self.assertEqual(act, choices[name][t, 0, 0])
                k = int(future[t, 0] < rates[t//audit.BLOCK])
                practice, _, total = bank[i, 0, act, k]
                past.append((act, prices[k]*practice))
                test += prices[k]*total
            self.assertAlmostEqual(costs[name][0, 0], 100*test/(rd.SIZE*rd.TEST))

        # Erase all test measurements. No choice may change.
        bank[..., 1:] = 0
        again, zero, _ = audit.replay(bank, randoms, rates, prices)
        for name, a in choices.items():
            np.testing.assert_array_equal(a, again[name])
            self.assertFalse(zero[name].any())


if __name__ == '__main__':
    unittest.main()
