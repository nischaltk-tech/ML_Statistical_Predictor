"""Two-length LTspice study. Keep the circuit fixed when resuming."""
import csv
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
import numpy as np
from real_baseline import DATA, measure


def simulate(x):
    start = perf_counter()
    return (*x, measure(x), perf_counter() - start)


def collect(name, seed, n, baseline=False):
    X = np.random.default_rng(seed).standard_normal((n, 2))
    path = DATA / name
    if not path.exists():
        with path.open("x", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["xi1", "xi2", "delay_ps", "runtime_s"])
            if baseline:
                original = np.loadtxt(DATA / "pce_training_data.csv", delimiter=",", skiprows=1)
                np.testing.assert_array_equal(original[:, :2], X[:12])
                writer.writerows([*row, ""] for row in original)
    with path.open() as inp:
        rows = list(csv.reader(inp))[1:]
    if rows:
        saved = np.array([row[:3] for row in rows], dtype=float)
        np.testing.assert_array_equal(saved[:, :2], X[:len(rows)])
        if not np.all(np.isfinite(saved[:, 2]) & (saved[:, 2] > 0)):
            raise ValueError(path)
    with path.open("a", newline="") as out, ThreadPoolExecutor(6) as pool:
        writer = csv.writer(out)
        for start in range(len(rows), n, 24):
            for row in pool.map(simulate, X[start:start+24]):
                writer.writerow(row)
                out.flush()
            print(name, min(start+24, n), "/", n, flush=True)
    return np.loadtxt(path, delimiter=",", skiprows=1, usecols=(0, 1, 2))


if __name__ == "__main__":
    train = collect("train_d2_seed42.csv", 42, 20, True)
    reference = collect("mc_d2_seed123.csv", 123, 1000)
