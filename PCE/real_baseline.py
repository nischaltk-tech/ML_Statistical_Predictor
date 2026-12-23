"""Run from the project root with python PCE/real_baseline.py."""
import sys
from pathlib import Path
import numpy as np
from basis import generate_indices, build_basis
from pce import fit_pce, predict, calculate_statistics
from validation import rmse, loo_error

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Simulator.phaseC import f

DATA = ROOT / "Data"


def measure(x):
    delay = f(x) * 1e12
    if not np.isfinite(delay) or delay <= 0:
        raise RuntimeError(f"Invalid delay for {x}. Check Simulator/results.")
    return delay


def dataset(name, count, seed):
    X = np.random.default_rng(seed).standard_normal((count, 2))
    y = np.array([measure(x) for x in X])
    np.savetxt(DATA / name, np.column_stack((X, y)), delimiter=",",
               header="xi1,xi2,delay_ps", comments="")
    return X, y


def main():
    DATA.mkdir(exist_ok=True)
    for point in [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1], [0, 0]]:
        print(point, measure(point), "ps")

    indices = generate_indices(2, 2)
    X, y = dataset("pce_training_data.csv", 2 * len(indices), 42)
    A = build_basis(X, indices)
    c = fit_pce(A, y)
    np.savetxt(DATA / "pce_d2_p2.csv", np.column_stack((indices, c)),
               fmt=["%d", "%d", "%.17g"], delimiter=",",
               header="degree_n,degree_p,coefficient_ps", comments="")
    mean, _, std = calculate_statistics(c, indices)
    print("Mean and standard deviation (ps)", mean, std)
    print("Normalized LOO squared error", loo_error(A, y, c))
    test, actual = dataset("pce_test_data.csv", 32, 43)
    predicted = predict(test, indices, c)
    error = rmse(actual, predicted)
    print("Test RMSE (ps)", error, "percent of test mean", 100 * error / actual.mean())


if __name__ == "__main__":
    main()
