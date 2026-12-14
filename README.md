Problem Statement: ML based fast statistical predictor for large circuits: Device manufacturing variability leads to variability of circuit level metrics. We need a framework to predict this circuit level statistics efficiently. You will need to read up on semiconductor device variability and its sources, polynomial chaos and neural networks

Project Workflow
1. Circuit Modeling: Design a CMOS inverter in LTspice and automate propagation delay measurements using Python.
2. Parameter Variation: Introduce Gaussian variability with a 5% standard deviation, progressively increasing the number of uncertain parameters from 2 to 15.
3. Monte Carlo Simulation: Perform repeated circuit simulations to establish reference delay statistics.
4. Polynomial Chaos Expansion: Construct a Hermite polynomial-based surrogate model using least-squares regression to predict delay statistics.
5. Sensitivity Analysis: Identify the parameters that contribute most significantly to propagation delay variability.
6. Performance Comparison: Compare MC and PCE in terms of statistical accuracy, execution time, simulation count and computational complexity.
7. Bottleneck Identification: Determine whether and at what dimensionality PCE becomes computationally more expensive than Monte Carlo at equivalent accuracy.
8. Documentation: Record experimental results, conclusions and insights for future ML-based circuit prediction.
