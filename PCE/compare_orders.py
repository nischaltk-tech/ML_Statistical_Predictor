"""Analyze saved runs without launching LTspice."""
import csv
from pathlib import Path
import numpy as np
from basis import generate_indices, build_basis
from pce import fit_pce, calculate_statistics, predict
from validation import loo_error, rmse

DATA = Path(__file__).resolve().parents[1] / "Data"


def load(name, seed, n):
    rows = np.loadtxt(DATA / name, delimiter=",", skiprows=1, usecols=(0, 1, 2))
    np.testing.assert_array_equal(rows[:, :2], np.random.default_rng(seed).standard_normal((n, 2)))
    if not np.all(np.isfinite(rows[:, 2]) & (rows[:, 2] > 0)):
        raise ValueError(name)
    return rows[:, :2], rows[:, 2]


def write(name, results):
    with (DATA / name).open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)


def main():
    X, y = load("train_d2_seed42.csv", 42, 20)
    test, actual = load("mc_d2_seed123.csv", 123, 1000)
    mu, sd = actual.mean(), actual.std(ddof=1)
    rng = np.random.default_rng(2026)
    boot = rng.choice(actual, (5000, len(actual)))
    summary = []
    for label, estimate, samples in [
        ("mean", mu, boot.mean(axis=1)),
        ("std", sd, boot.std(axis=1, ddof=1)),
    ]:
        lo, hi = np.percentile(samples, [2.5, 97.5])
        summary.append(dict(metric=label, mc_ps=estimate, ci95_low_ps=lo, ci95_high_ps=hi))
        print(label, estimate, lo, hi)
    write("mc_summary_d2.csv", summary)
    results = []
    predictions = [actual]
    names = ["ltspice_ps"]
    for p in (1, 2, 3):
        indices = generate_indices(2, p)
        for n in sorted({2 * len(indices), len(y)}):
            A = build_basis(X[:n], indices)
            c = fit_pce(A, y[:n])
            mean, _, std = calculate_statistics(c, indices)
            pred = predict(test, indices, c)
            predictions.append(pred)
            names.append(f"p{p}_n{n}_ps")
            error = rmse(actual, pred)
            results.append(dict(order=p, train_n=n, mean_ps=mean, std_ps=std,
                                mean_gap_pct=100*abs(mean-mu)/mu, std_gap_pct=100*abs(std-sd)/sd,
                                rmse_ps=error, rmse_pct_mean=100*error/mu,
                                paired_mean_diff_ps=pred.mean()-mu,
                                paired_std_diff_ps=pred.std(ddof=1)-sd,
                                loo_normalized_mse=loo_error(A, y[:n], c),
                                condition_number=np.linalg.cond(A)))
            print(p, n, mean, std, error, 100*error/mu)
    write("order_comparison_d2.csv", results)
    np.savetxt(DATA / "predictions_d2.csv", np.column_stack([test, *predictions]),
               delimiter=",", header="xi1,xi2," + ",".join(names), comments="")


if __name__ == "__main__":
    main()
