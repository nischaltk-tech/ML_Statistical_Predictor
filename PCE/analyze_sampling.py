"""Compare training designs on the frozen 1000-point LTspice test set."""
import csv
import numpy as np
from sampling_study import PATH, designs
from compare_orders import load, write
from basis import generate_indices, build_basis
from pce import fit_pce, calculate_statistics, predict
from validation import rmse


def corrected_sd(actual, pred, mean, variance):
    # Fixed seed-42 quadratic control. Integrate its moments analytically,
    # then estimate the two residual moments on paired LTspice observations.
    delta = actual - pred
    second = delta * (actual + pred - 2 * mean)
    def estimate(a, b):
        return np.sqrt(variance + b.mean(axis=-1) - a.mean(axis=-1)**2)
    rng = np.random.default_rng(789)
    draws = []
    for _ in range(50):
        idx = rng.integers(len(actual), size=(100, len(actual)))
        draws.extend(estimate(delta[idx], second[idx]))
    return estimate(delta, second), *np.percentile(draws, [2.5, 97.5])


def main():
    test, actual = load("mc_d2_seed123.csv", 123, 1000)
    old, delays = load("train_d2_seed42.csv", 42, 20)
    with PATH.open() as inp:
        saved = list(csv.DictReader(inp))
    results = []
    held_out = set(map(tuple, test))
    for method, seed, size, X in designs():
        rows = [[float(r[k]) for k in ("xi1", "xi2", "delay_ps")] for r in saved
                if (r["method"], int(r["seed"]), int(r["size"])) == (method, seed, size)]
        if method == "iid" and seed == 42:
            rows = np.vstack((np.column_stack((old, delays)), rows))
        rows = np.asarray(rows)
        np.testing.assert_array_equal(rows[:, :2], X)
        assert held_out.isdisjoint(map(tuple, X))
        y = rows[:, 2]
        assert np.all(np.isfinite(y) & (y > 0))
        for order in (2, 3):
            indices = generate_indices(2, order)
            for ratio in (2, 3):
                n = len(indices) * ratio
                if method == "lhs" and n != size:
                    continue
                A = build_basis(X[:n], indices)
                c = fit_pce(A, y[:n])
                mean, variance, sd = calculate_statistics(c, indices)
                pred = predict(test, indices, c)
                if (method, seed, n) == ("iid", 42, 12):
                    ref, low, high = corrected_sd(actual, pred, mean, variance)
                    print("Corrected SD and bootstrap interval", ref, low, high)
                    write("corrected_sd.csv", [dict(raw_mc_ps=actual.std(ddof=1),
                          corrected_ps=ref, low_ps=low, high_ps=high)])
                results.append(dict(method=method, seed=seed, order=order, ratio=ratio, n=n,
                    mean_ps=mean, sd_ps=sd, rmse_ps=rmse(actual, pred),
                    raw_gap_pct=100*abs(sd/actual.std(ddof=1)-1),
                    paired_gap_pct=100*abs(pred.std()/actual.std()-1),
                    corrected_gap_pct=100*abs(sd/ref-1)))
    assert len(results) == 24
    write("sampling_fits.csv", results)
    summary = []
    for key in sorted({(r["method"], r["order"], r["ratio"]) for r in results}):
        group = [r for r in results if (r["method"], r["order"], r["ratio"]) == key]
        stats = dict(method=key[0], order=key[1], ratio=key[2], n=group[0]["n"])
        for field in ("rmse_ps", "raw_gap_pct", "paired_gap_pct", "corrected_gap_pct"):
            values = [r[field] for r in group]
            stats["median_"+field] = np.median(values)
            stats["max_"+field] = max(values)
        summary.append(stats)
    write("sampling_summary.csv", summary)


if __name__ == "__main__":
    main()
