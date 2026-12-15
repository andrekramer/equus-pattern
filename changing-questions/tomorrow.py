"""Two listeners and one more label. Run with python3 changing-questions/tomorrow.py.

All arithmetic is exact. The count model and the independent assessment
use different probabilities. See TwoListeners.lean and ResponseTriangle.lean.
"""
from fractions import Fraction as F


def pair_loss(q, r, threshold):
    """Cost of requiring one action for two equally likely beliefs."""
    a, b = q - threshold, r - threshold
    separate = max(0, a) + max(0, b)
    together = max(0, a + b)
    loss = separate - together
    assert loss == (abs(a) + abs(b) - abs(a + b)) / 2
    return loss


def listeners():
    low, neutral, high = F(1, 5), F(1, 2), F(4, 5)
    print("Merged beliefs     Cost at 35%     Cost at 65%")
    for x, y in [(low, neutral), (neutral, high), (low, high)]:
        costs = [pair_loss(x, y, t) for t in (F(7, 20), F(13, 20))]
        print(f"{str(x):>4} and {str(y):<4}      {str(costs[0]):>6}          {str(costs[1]):>6}")
    assert pair_loss(low, neutral, F(7, 20)) == F(3, 20)
    assert pair_loss(low, neutral, F(13, 20)) == 0


def brier(p, q):
    """Expected squared error on an independent label at true rate q."""
    return (1 - q) * p**2 + q * (1 - p)**2


def update(mass, q):
    # Balanced banks and one prior count for each possible label.
    p = F(1, 2)
    low = (1 + p * mass) / (3 + mass)
    high = (2 + p * mass) / (3 + mass)
    gap = high - low
    # The model gives the next label probability p.
    area = (high - low) * pair_loss(low, high, p) / 2
    assert (low + high) / 2 == p and area == p * (1 - p) * gap**2
    # The evaluator uses q for both the training and assessment draws.
    after = (1 - q) * brier(low, q) + q * brier(high, q)
    improvement = brier(p, q) - after
    assert improvement == 2 * gap * (q - p)**2 - area
    return gap, area, improvement


def tomorrow():
    banks = [(38, 2), (2, 38)]
    print("\nBoth learners report 1/2 today and after the delay.")
    print("Fast evidence halves. Slow evidence is retained.")
    print("Fast  Slow  Mass     Gap      Area    Brier improvement    Action")
    for fast, slow in banks:
        mass = F(fast, 2) + slow
        gap, area, gain = update(mass, F(7, 16))
        assert update(mass, F(9, 16)) == (gap, area, gain)
        decision = "take" if gain > 0 else "skip" if gain < 0 else "either"
        print(f"{fast:>4}  {slow:>4}  {str(mass):>4}  {str(gap):>6}  "
              f"{str(area):>8}  {str(gain):>19}    {decision}")
    # Taking the same step on these equally confident learners has opposite effects.
    assert update(21, F(7, 16))[-1] == -F(1, 9216)
    assert update(39, F(7, 16))[-1] == F(5, 112896)
    # With equal retention rates, exchanging the two banks makes no difference.
    assert len({update(F(f+s, 2), F(7, 16)) for f, s in banks}) == 1


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the exact checks are active.")
    listeners()
    tomorrow()
