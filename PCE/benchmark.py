import time
import numpy as np

from basis import generate_indices, build_basis
from sampling import generate_samples
from pce import fit_pce, calculate_statistics
from simulator import multidimensional_simulator
from simulator import exact_statistics
from validation import relative_error


def benchmark_pce(d, p, ratio=2):

    total_start = time.perf_counter()

    # Multi-indices and sampling
    start = time.perf_counter()

    indices = generate_indices(d, p)

    P = len(indices)
    N = ratio * P

    X = generate_samples(d, N)

    sampling_time = time.perf_counter() - start

    # Simulator evaluations
    start = time.perf_counter()

    y = np.array([
        multidimensional_simulator(x)
        for x in X
    ])

    simulation_time = time.perf_counter() - start

    # Basis construction
    start = time.perf_counter()

    Psi = build_basis(X, indices)

    basis_time = time.perf_counter() - start

    # Regression
    start = time.perf_counter()

    c = fit_pce(Psi, y)

    regression_time = time.perf_counter() - start

    # Statistics
    start = time.perf_counter()

    mean, variance, std = calculate_statistics(
        c, indices
    )

    statistics_time = time.perf_counter() - start

    total_time = time.perf_counter() - total_start

    # Basis matrix memory in MiB
    memory = Psi.nbytes / (1024**2)

    exact_mean, exact_var, exact_std = (
        exact_statistics(d)
    )

    return {
        "d": d,
        "p": p,
        "P": P,
        "N": N,
        "mean": mean,
        "std": std,
        "mean_error": relative_error(
            mean, exact_mean
        ),
        "std_error": relative_error(
            std, exact_std
        ),
        "sampling_time": sampling_time,
        "simulation_time": simulation_time,
        "basis_time": basis_time,
        "regression_time": regression_time,
        "statistics_time": statistics_time,
        "total_time": total_time,
        "basis_memory_MiB": memory
    }