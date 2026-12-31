"""Summarise frozen runs in monty-hall.csv. Intervals use independent seeds."""
from collections import Counter
import csv
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

from monty_hall import HOSTS, QUESTIONS, READOUTS, ROUNDS, SEEDS

PATH = Path(__file__).with_name("monty-hall.csv")


def interval(sample):
    m = mean(sample)
    half = 2 * stdev(sample) / sqrt(len(sample))
    return f"{m:.5f} [{m-half:.5f}, {m+half:.5f}]"


def blocks(rows, host, readout):
    index = {(int(row["seed"]), row["question"]): row for row in rows
             if row["host"] == host and row["readout"] == readout}
    groups = {q: [index[seed, q] for seed in SEEDS] for q in QUESTIONS}
    chosen = [r for seed in SEEDS for q in QUESTIONS if (r := index[seed, q])["selected"] == "1"]
    assert [int(r["seed"]) for r in chosen] == list(SEEDS)
    return {**groups, "selected": chosen}


def summary(rows):
    n = ROUNDS["decision"]
    for host in HOSTS:
        print("\n", host)
        targets = blocks(rows, host, "frequency")
        print("Rejected", {phase: sum(int(r["rejected_"+phase]) for r in targets["pool"])
                            for phase in ROUNDS})
        for readout in READOUTS:
            data = blocks(rows, host, readout)
            print(readout, dict(Counter(r["question"] for r in data["selected"])))
            print("question, mean selection gain, test MSE, wins, erased, paired gain ± 2 SE")
            followed = [data[r["question"]][i] for i, r in enumerate(targets["selected"])]
            for q, group in {**data, "by_frequency": followed}.items():
                gain = mean(float(p["selection_mse"]) - float(r["selection_mse"])
                            for p, r in zip(data["pool"], group))
                mse = mean(float(r["test_mse"]) for r in group)
                wins = [int(r["wins"]) / n for r in group]
                erased = [int(r["erased_wins"]) / n for r in group]
                print(f"{q:16s} {gain:+.5f} {mse:.5f} {mean(wins):.5f} {mean(erased):.5f}",
                      interval([w-e for w, e in zip(wins, erased)]))
            mark = data["first_mark"]
            print("First mark mean match / mismatch forecasts",
                  *(f"{mean(float(r[k]) for r in mark):.5f}" for k in ("p_match", "p_mismatch")))
            print("First mark test gain",
                  interval([float(a["test_mse"]) - float(b["test_mse"])
                            for a, b in zip(data["pool"], mark)]))
            print("Selected wins", interval([int(r["wins"]) / n for r in data["selected"]]))

        raw = blocks(rows, host, "raw")["selected"]
        corrected = blocks(rows, host, "corrected")["selected"]
        print("Raw to corrected choices",
              Counter((a["question"], b["question"]) for a, b in zip(raw, corrected)))
        print("Corrected minus raw wins",
              interval([(int(b["wins"])-int(a["wins"])) / n for a, b in zip(raw, corrected)]))


if __name__ == "__main__":
    with PATH.open(newline="") as f:
        summary(list(csv.DictReader(f)))
