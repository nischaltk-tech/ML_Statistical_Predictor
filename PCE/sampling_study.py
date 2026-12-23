"""Collect independent designs, reusing prefixes only for IID Gaussian draws."""
import csv
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from sampling import generate_samples
from order_study import simulate
from real_baseline import DATA

PATH = DATA / "sampling_d2.csv"
SEEDS = (42, 73, 101)
SIZES = (12, 18, 20, 30)


def designs():
    for seed in SEEDS:
        yield "iid", seed, 30, np.random.default_rng(seed).standard_normal((30, 2))
        for n in SIZES:
            yield "lhs", seed, n, generate_samples(2, n, seed)


def collect():
    original = np.loadtxt(DATA / "train_d2_seed42.csv", delimiter=",", skiprows=1,
                          usecols=(0, 1, 2))
    pending = []
    for method, seed, n, X in designs():
        if method == "iid" and seed == 42:
            np.testing.assert_array_equal(original[:, :2], X[:20])
            X = X[20:]
        pending.extend((method, seed, n, *x) for x in X)
    if not PATH.exists():
        with PATH.open("x", newline="") as out:
            csv.writer(out).writerow(["method", "seed", "size", "xi1", "xi2", "delay_ps", "runtime_s"])
    with PATH.open() as inp:
        rows = list(csv.reader(inp))[1:]
    for i, row in enumerate(rows):
        if row[:5] != list(map(str, pending[i])) or not 0 < float(row[5]) < np.inf:
            raise ValueError(f"Invalid checkpoint row {i}")
    with PATH.open("a", newline="") as out, ThreadPoolExecutor(5) as pool:
        writer = csv.writer(out)
        for i in range(len(rows), len(pending), 25):
            batch = pending[i:i+25]
            for item, result in zip(batch, pool.map(simulate, [r[3:] for r in batch])):
                writer.writerow((*item[:3], *result))
                out.flush()
            print(i + len(batch), "/", len(pending), flush=True)


if __name__ == "__main__":
    collect()
