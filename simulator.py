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