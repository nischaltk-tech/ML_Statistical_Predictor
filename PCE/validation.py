import numpy as np

def relative_error(predicted, reference):

    return abs(
        (predicted - reference) / reference
    ) * 100

def rmse(y_actual, y_predicted):

    return np.sqrt(
        np.mean((y_actual - y_predicted)**2)
    )


def r_squared(y_actual, y_predicted):

    ss_res = np.sum(
        (y_actual - y_predicted)**2
    )

    ss_tot = np.sum(
        (y_actual - np.mean(y_actual))**2
    )

    return 1 - ss_res / ss_tot

def loo_error(Psi, y, c):

    # Predictions on training data
    y_pred = Psi @ c

    # QR decomposition
    Q, R = np.linalg.qr(Psi, mode="reduced")

    # Leverage values
    h = np.sum(Q**2, axis=1)

    if np.any(1 - h < 1e-12):
        raise ValueError("LOOCV is unstable")

    # Leave-one-out residuals
    residuals = (y - y_pred) / (1 - h)

    numerator = np.sum(residuals**2)

    denominator = np.sum(
        (y - np.mean(y))**2
    )

    return numerator / denominator