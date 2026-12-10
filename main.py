import numpy as np

from basis import generate_indices, build_basis
from sampling import generate_samples
from simulator import fake_simulator
from pce import fit_pce, calculate_statistics

# Configuration
d = 2
p = 2

# Step 1: Generate multi-indices
indices = generate_indices(d, p)

P = len(indices)
N = 2 * P

# Step 2: Generate training samples
X = generate_samples(d, N)

# Step 3: Evaluate the simulator
y = np.array([
    fake_simulator(x) for x in X
])

# Step 4: Build Hermite basis
Psi = build_basis(X, indices)

# Step 5: Fit coefficients
c = fit_pce(Psi, y)

# Step 6: Calculate statistics
mean, variance, std = calculate_statistics(
    c, indices
)

# Display results
print("Number of variables:", d)
print("Polynomial order:", p)
print("Number of terms:", P)
print("Number of simulations:", N)

print("\nCoefficients:", c)

print("Mean:", mean)
print("Variance:", variance)
print("Standard deviation:", std)