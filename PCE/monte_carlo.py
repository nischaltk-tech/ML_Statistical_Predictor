import numpy as np
from simulator import fake_simulator

def run_monte_carlo(d, N, seed=123):

    rng = np.random.default_rng(seed)

    # Generate independent Gaussian samples
    X = rng.standard_normal((N, d))

    # Evaluate the simulator
    y = np.array([
        fake_simulator(x) for x in X
    ])

    mean = np.mean(y)
    variance = np.var(y, ddof=1)
    std = np.sqrt(variance)

    return mean, variance, std, y