import numpy as np
from math import factorial, prod

def fit_pce(Psi, y):

    c, residuals, rank, s = np.linalg.lstsq(
        Psi, y, rcond=None
    )

    if rank < Psi.shape[1]:
        raise ValueError("Basis matrix is rank deficient")

    return c


def calculate_statistics(c, indices):

    mean = c[0]

    variance = 0

    for j in range(1, len(c)):

        alpha = indices[j]

        norm_squared = prod(
            factorial(a) for a in alpha
        )

        variance += c[j]**2 * norm_squared

    std = np.sqrt(variance)

    return mean, variance, std

from basis import build_basis

def predict(X, indices, c):

    Psi = build_basis(X, indices)

    return Psi @ c