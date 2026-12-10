from scipy.stats import qmc, norm

def generate_samples(d, N, seed=42):

    sampler = qmc.LatinHypercube(
        d=d,
        seed=seed
    )

    uniform_samples = sampler.random(n=N)

    gaussian_samples = norm.ppf(uniform_samples)

    return gaussian_samples