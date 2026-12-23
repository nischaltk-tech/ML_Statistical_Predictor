import numpy as np
from math import factorial, prod

def calculate_sobol(c, indices):

    d = len(indices[0])

    first_order = np.zeros(d)
    total_order = np.zeros(d)

    total_variance = 0.0

    for coefficient, alpha in zip(c, indices):

        # Identify active parameters
        active = [
            i for i in range(d)
            if alpha[i] > 0
        ]

        # Skip constant term
        if len(active) == 0:
            continue

        # Calculate variance contribution
        norm_squared = prod(
            factorial(a) for a in alpha
        )

        contribution = (
            coefficient**2 * norm_squared
        )

        total_variance += contribution

        # First-order contribution
        if len(active) == 1:
            first_order[active[0]] += contribution

        # Total-order contribution
        for i in active:
            total_order[i] += contribution

    if total_variance == 0:
        raise ValueError("Output variance is zero")

    first_order /= total_variance
    total_order /= total_variance

    return first_order, total_order