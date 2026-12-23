def fake_simulator(x):

    x1 = x[0]
    x2 = x[1]

    delay = (
        10
        + 2*x1
        + 3*x2
        + 0.5*(x1**2 - 1)
        + 0.4*x1*x2
        + 0.6*(x2**2 - 1)
    )

    return delay

import numpy as np

def multidimensional_simulator(x):

    d = len(x)

    # Different weights for each variable
    weights = np.linspace(0.5, 2.0, d)

    # Linear effects
    linear = np.sum(weights * x)

    # Quadratic effects
    quadratic = 0.2 * np.sum(x**2 - 1)

    # Interaction effects
    interaction = 0.1 * np.sum(
        x[:-1] * x[1:]
    )

    # Cubic effects
    cubic = 0.05 * np.sum(x**3 - 3*x)

    return (
        10
        + linear
        + quadratic
        + interaction
        + cubic
    )

def exact_statistics(d):

    weights = np.linspace(0.5, 2.0, d)

    mean = 10

    variance = (
        np.sum(weights**2)
        + 0.095*d
        + 0.01*(d - 1)
    )

    return mean, variance, np.sqrt(variance)