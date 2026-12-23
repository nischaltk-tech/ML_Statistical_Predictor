import numpy as np
import time

from basis import generate_indices, build_basis
from sampling import generate_samples

import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
sys.path.append(str(root_dir))

from Simulator import phaseC

from pce import fit_pce, calculate_statistics, predict
from monte_carlo import run_monte_carlo
from validation import relative_error, rmse
from validation import r_squared, loo_error

d = 2
p = 2

exact_mean = 10
exact_std = np.sqrt(14.38)

# -----------------------
# PCE
# -----------------------

start = time.perf_counter()

indices = generate_indices(d, p)

P = len(indices)
N = 2 * P

X = generate_samples(d, N)

y = []

start = time.perf_counter()

for i, x in enumerate(X):

    delay = phaseC.f(x) * 1e12

    if not np.isfinite(delay):
        raise RuntimeError("Simulation failed")

    y.append(delay)

    print(f"Run {i+1}/{N}: {delay:.6f} ps")

y = np.array(y)

data = np.column_stack((X, y))

np.savetxt(
    "pce_training_data.csv",
    data,
    delimiter=",",
    header="xi1,xi2,delay_ps",
    comments=""
)
end = time.perf_counter()

print("Simulation time:", end - start)

Psi = build_basis(X, indices)

c = fit_pce(Psi, y)

mean, variance, std = calculate_statistics(
    c, indices
)

pce_time = time.perf_counter() - start

# -----------------------
# MONTE CARLO
# -----------------------

start = time.perf_counter()

mc_mean, mc_var, mc_std, mc_y = run_monte_carlo(
    d, 100000
)

mc_time = time.perf_counter() - start

# -----------------------
# VALIDATION
# -----------------------

X_test = generate_samples(d, 500, seed=99)

y_actual = np.array([
    phaseC.f(x) * 1e12 for x in X_test
])

y_predicted = predict(X_test, indices, c)

# -----------------------
# RESULTS
# -----------------------

print("PCE RESULTS")
print("Samples:", N)
print("Mean:", mean)
print("Standard deviation:", std)
print("Time:", pce_time)

print("\nMONTE CARLO RESULTS")
print("Samples:", 100000)
print("Mean:", mc_mean)
print("Standard deviation:", mc_std)
print("Time:", mc_time)

print("\nACCURACY")
print("PCE mean error:",
      relative_error(mean, exact_mean))

print("PCE SD error:",
      relative_error(std, exact_std))

print("MC mean error:",
      relative_error(mc_mean, exact_mean))

print("MC SD error:",
      relative_error(mc_std, exact_std))

print("RMSE:", rmse(y_actual, y_predicted))

print("R squared:",
      r_squared(y_actual, y_predicted))

print("LOO error:", loo_error(Psi, y, c))

print("Speedup:", mc_time / pce_time)

import matplotlib.pyplot as plt

plt.scatter(
    y_actual,
    y_predicted,
    alpha=0.5
)

minimum = min(y_actual.min(), y_predicted.min())
maximum = max(y_actual.max(), y_predicted.max())

plt.plot(
    [minimum, maximum],
    [minimum, maximum],
    "r--"
)

plt.xlabel("Actual Delay")
plt.ylabel("Predicted Delay")
plt.title("PCE Model Validation")
plt.grid()
plt.show()


from sensitivity import calculate_sobol

S_first, S_total = calculate_sobol(c, indices)

print("\nSOBOL SENSITIVITY ANALYSIS")

for i in range(d):

    print(f"\nParameter {i+1}")
    print("First-order:", S_first[i])
    print("Total-order:", S_total[i])

print("\nSum of first-order indices:",
      np.sum(S_first))

print("Interaction contribution:",
      1 - np.sum(S_first))