from itertools import combinations_with_replacement

def generate_indices(d, p):

    indices = []

    for degree in range(p + 1):

        for combo in combinations_with_replacement(
            range(d), degree
        ):

            alpha = [0] * d

            for i in combo:
                alpha[i] += 1

            indices.append(tuple(alpha))

    return indices

import numpy as np
from scipy.special import eval_hermitenorm

def build_basis(X, indices):

    N, d = X.shape
    P = len(indices)

    Psi = np.ones((N, P))

    for j, alpha in enumerate(indices):

        for i in range(d):

            Psi[:, j] *= eval_hermitenorm(
                alpha[i],
                X[:, i]
            )

    return Psi