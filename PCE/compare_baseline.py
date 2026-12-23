"""Compare the saved quadratic surrogate against independent Gaussian LTspice runs."""
import numpy as np
from real_baseline import DATA
from pce import calculate_statistics, predict
from sensitivity import calculate_sobol
from validation import rmse


def main():
    model = np.loadtxt(DATA / "pce_d2_p2.csv", delimiter=",", skiprows=1)
    indices = model[:, :2].astype(int).tolist()
    c = model[:, 2]
    test = np.loadtxt(DATA / "pce_test_data.csv", delimiter=",", skiprows=1)
    X, y = test[:, :2], test[:, 2]
    if not np.allclose(X, np.random.default_rng(43).standard_normal(X.shape)):
        raise ValueError("Expected the independent seed-43 Gaussian test set")
    predicted = predict(X, indices, c)
    mean, _, std = calculate_statistics(c, indices)
    # Resample whole rows so both models see the same inputs in each replicate.
    rows = np.random.default_rng(123).integers(len(y), size=(10000, len(y)))
    summary = []
    for label, statistic, exact in [
        ("mean", np.mean, mean),
        ("std", lambda a, axis: np.std(a, axis=axis, ddof=1), std),
    ]:
        mc = statistic(y, axis=0)
        boot = statistic(y[rows], axis=1)
        low, high = np.percentile(boot, [2.5, 97.5])
        paired = statistic(predicted, axis=0) - mc
        summary.append([label, exact, mc, low, high, abs(exact-mc)/mc*100, paired])
    header = "metric,pce_ps,mc_ps,mc_ci95_low_ps,mc_ci95_high_ps,gap_pct,paired_pce_minus_mc_ps"
    np.savetxt(DATA / "comparison_d2_p2.csv", summary, fmt="%s", delimiter=",",
               header=header, comments="")
    print(header, *summary, sep="\n")
    print("MC samples", len(y), "RMSE (ps)", rmse(y, predicted))
    first, total = calculate_sobol(c, indices)
    print("Ln, Lp first-order", first, "total-order", total)
    np.savetxt(DATA / "sobol_d2_p2.csv", np.column_stack((["Ln", "Lp"], first, total)),
               fmt="%s", delimiter=",", header="parameter,first_order,total_order", comments="")


if __name__ == "__main__":
    main()
