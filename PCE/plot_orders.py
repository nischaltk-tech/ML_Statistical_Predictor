"""Plot the three 2P fits from compare_orders.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from compare_orders import DATA


def main():
    data = np.genfromtxt(DATA / "predictions_d2.csv", delimiter=",", names=True)
    actual = data["ltspice_ps"]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5), sharex=True, sharey=True)
    fig.subplots_adjust(left=.08, right=.98, top=.74, bottom=.17, wspace=.09)
    fig.text(.08, .91, "Inverter delay prediction errors", weight="bold", fontsize=17)
    fig.text(.08, .84, "1,000 independent LTspice runs   /   Two channel lengths   /   5% Gaussian variation",
             color="#415366")
    for ax, p, n, color in zip(axes, (1, 2, 3), (6, 12, 20), ("#9a481c", "#16688d", "#087665")):
        residual = data[f"p{p}_n{n}_ps"] - actual
        ax.scatter(actual, residual, color=color, alpha=.45, s=9, linewidths=0)
        ax.axhline(0, color="#283949", lw=.9)
        ax.set_title(f"Order {p}  ·  {n} training runs", fontsize=11, loc="left")
        ax.text(.04, .94, f"RMSE {np.sqrt(np.mean(residual**2)):.4f} ps",
                transform=ax.transAxes, va="top", bbox=dict(fc="white", ec="none", alpha=.9))
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.2)
    axes[0].set_ylabel("PCE − LTspice (ps)")
    fig.supxlabel("LTspice delay (ps)", y=.045, fontsize=11)
    fig.savefig(DATA / "order_errors_d2.png", dpi=160)


if __name__ == "__main__":
    main()
