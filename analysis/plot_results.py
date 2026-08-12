"""Create publication figures from the analytical model and simulation output."""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"
RESULTS = ROOT / "results" / "simulation.csv"


def style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.labelsize": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
        }
    )


def save(fig: plt.Figure, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(FIGURES / f"{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def policy_path() -> None:
    fig, ax = plt.subplots(figsize=(9.2, 2.45))
    ax.axis("off")
    nodes = [
        (0.07, "Alice\nrestricted PUSD", "#dbeafe"),
        (0.32, "Approved wrapper\nlocks PUSD", "#dcfce7"),
        (0.59, "Transferable receipt\npolicy not inherited", "#fef3c7"),
        (0.86, "Bob controls\neconomic claim", "#fee2e2"),
    ]
    for x, label, colour in nodes:
        ax.text(
            x,
            0.52,
            label,
            ha="center",
            va="center",
            fontsize=10,
            bbox=dict(boxstyle="round,pad=0.55", facecolor=colour, edgecolor="#334155", linewidth=1.2),
        )
    for left, right in zip(nodes[:-1], nodes[1:]):
        ax.annotate("", xy=(right[0] - 0.09, 0.52), xytext=(left[0] + 0.09, 0.52),
                    arrowprops=dict(arrowstyle="->", color="#475569", lw=1.7))
    ax.text(0.195, 0.72, "allowed transfer", ha="center", color="#166534", fontsize=9)
    ax.text(0.455, 0.72, "receipt mint", ha="center", color="#92400e", fontsize=9)
    ax.text(0.725, 0.72, "unrestricted transfer", ha="center", color="#991b1b", fontsize=9)
    ax.text(0.5, 0.08, "Every PUSD transfer satisfies the token rule; the end-to-end destination policy does not.",
            ha="center", fontsize=9.5, color="#334155")
    save(fig, "semantic_policy_leakage")


def escape_curves() -> None:
    venues = np.arange(1, 21)
    c, b = 0.8, 0.8
    fig, ax = plt.subplots(figsize=(7.2, 4.25))
    for detection, colour in [(0.1, "#b91c1c"), (0.5, "#d97706"), (0.9, "#15803d")]:
        escape = 1 - (1 - c * b * (1 - detection)) ** venues
        ax.plot(venues, 100 * escape, marker="o", markersize=3.2, linewidth=2,
                label=f"Detection = {detection:.1f}", color=colour)
    ax.set_xlabel("Number of reachable venues")
    ax.set_ylabel("Probability of policy escape (%)")
    ax.set_title("Composability amplifies system-level policy leakage")
    ax.set_xlim(1, 20)
    ax.set_ylim(0, 102)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    save(fig, "escape_probability")


def heatmap() -> None:
    rows = []
    with RESULTS.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if float(row["composability"]) == 0.8 and float(row["bridge_access"]) == 0.8:
                rows.append(row)
    venues = [2, 5, 10, 20]
    detection = [0.1, 0.5, 0.9]
    matrix = np.array(
        [[100 * float(next(r["escape_rate"] for r in rows if int(r["venues"]) == v and float(r["detection"]) == d))
          for v in venues] for d in detection]
    )
    fig, ax = plt.subplots(figsize=(6.8, 3.7))
    image = ax.imshow(matrix, cmap="YlOrRd", vmin=0, vmax=100, aspect="auto")
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            ax.text(j, i, f"{matrix[i, j]:.1f}%", ha="center", va="center",
                    color="white" if matrix[i, j] > 55 else "#111827", fontweight="bold")
    ax.set_xticks(range(len(venues)), venues)
    ax.set_yticks(range(len(detection)), detection)
    ax.set_xlabel("Reachable venues")
    ax.set_ylabel("Detection probability")
    ax.set_title("Simulated escape rate at high composability and bridge access")
    fig.colorbar(image, ax=ax, label="Escape rate (%)", shrink=0.9)
    fig.tight_layout()
    save(fig, "escape_heatmap")


def main() -> None:
    style()
    policy_path()
    escape_curves()
    heatmap()


if __name__ == "__main__":
    main()

