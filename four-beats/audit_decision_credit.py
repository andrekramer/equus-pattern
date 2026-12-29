"""Compare bill forecasts with advice on the same practice stream and on transfer."""
import numpy as np

import audit_readiness as ar
import decision_credit as dc
import memory_span as ms


def picks(records):
    """The first two metrics alone are learner-visible. Retain one winner per fit."""
    decision, forecast = records[:, :2].sum(axis=0)
    return np.stack([dc.winner(decision), dc.winner(forecast)])


def transfer(fixed, selected):
    """Cross each practice learner with every test replay for the same fit."""
    by_fit = fixed.mean(axis=0).transpose(0, 2, 1)  # length, fit, replay
    return by_fit[selected, np.arange(by_fit.shape[1])]  # judge, learner, fit, replay


def distribution(x):
    lo, hi = np.percentile(x, [10, 90])
    return f'{x.mean():+.5f} (10th to 90th {lo:+.5f} to {hi:+.5f})'


def proportions(indices):
    return (100*np.bincount(indices.ravel(), minlength=len(dc.LABELS))/indices.size).round(2)


def describe_practice(records, cases, disagreement):
    print('Practice advice in order', *dc.LABELS)
    avg = records.mean(axis=(0, 3, 4))
    for label, values in zip(('One-bill estimate', 'Forecast RMSE',
                              'Both practice actions', 'Both test actions'), avg):
        print(label, (np.sqrt(values) if label == 'Forecast RMSE' else values).round(5))
    print('144 minus 48, estimated practice, forecast MSE, actual practice, test',
          (avg[:, 1] - avg[:, 2]).round(6))
    print('144 and 48 differ', f'{disagreement.mean():.3%}',
          'test saving on differences', round(float((avg[3, 1]-avg[3, 2])/disagreement.mean()), 5))
    # Balance by summing the same number of lives within each learner.
    for label, mask in [('steady', cases < 2), ('changed', cases >= 2)]:
        subset = records * mask[:, None, None, :, None]
        print(label, 'winners % (decision then forecast)', *map(proportions, picks(subset)))
    for i, case in enumerate(ms.CASES):
        x = records.transpose(0, 3, 1, 2, 4)[cases == i].mean(axis=(0, 3))
        print(case, '144 minus 48, estimate / actual practice / test',
              (x[[0, 2, 3], 1]-x[[0, 2, 3], 2]).round(5))


def describe_transfer(records, fixed, live, windows):
    print('Fresh errors per 100, fixed', *dc.LABELS, 'then online decision and forecast')
    costs = np.concatenate((fixed, live), axis=1)
    for label, table in zip(ms.CASES, costs):
        print(label, table.mean(axis=(1, 2)).round(5))
    print('Equal mean', costs.mean(axis=(0, 2, 3)).round(5))
    for n in dc.CHECKPOINTS:
        selected = picks(records[:n])
        decision, forecast = selected
        outcomes = transfer(fixed, selected)
        print(n, 'lives, decision then forecast %', *map(proportions, selected),
              f'different {np.mean(decision != forecast):.2%}',
              'costs', outcomes.mean(axis=(1, 2, 3)).round(5))
    delta = outcomes[1] - outcomes[0]
    print('Decision saving by fit', delta.mean(axis=(0, 2)).round(5))
    print('Over learners', distribution(delta.mean(axis=(1, 2))))
    print('Over replays', distribution(delta.mean(axis=(0, 1))))
    print('Online saving', distribution((live[:, 1]-live[:, 0]).mean(axis=(0, 2))))
    for name, hist in zip(('decision', 'forecast'), windows.sum(axis=0)):
        print(name, 'disagreements in preceding 48, mean',
              round(float(np.average(np.arange(len(hist)), weights=hist)), 3),
              'none', f'{hist[0]/hist.sum():.3%}')


def evaluate(verbose=True):
    practice = ar.load(ms.ARCHIVE, ranges=ms.RANGES)
    fresh = ar.load(dc.ARCHIVE, ranges=dc.RANGES)
    for schedule in dc.RANGES:
        if verbose:
            print(schedule, 'practice and independent transfer', flush=True)
        records, cases, diff = dc.practice(practice[schedule], schedule)
        fixed, live, windows = dc.test_costs(fresh[schedule], schedule)
        if verbose:
            describe_practice(records, cases, diff)
            describe_transfer(records, fixed, live, windows)
        yield schedule, records, fixed, live


if __name__ == '__main__':
    for _ in evaluate():
        pass
