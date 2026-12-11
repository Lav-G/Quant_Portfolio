
"""Generate the remaining Module 8 report figures."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "reports" / "output"

RISK_FILE = OUTPUT_DIR / "equal_weight_risk_contributions.csv"
SENSITIVITY_FILE = OUTPUT_DIR / "sensitivity_grid.csv"


def plot_risk_contributions() -> None:
    """Plot each ETF's share of equal-weight portfolio risk."""

    data = pd.read_csv(RISK_FILE)

    if "Unnamed: 0" in data.columns:
        data = data.rename(columns={"Unnamed: 0": "ETF"})

    data = data.sort_values("risk_share_pct", ascending=True)

    fig, ax = plt.subplots(figsize=(11, 6))

    bars = ax.barh(data["ETF"], data["risk_share_pct"])

    ax.axvline(
        12.5,
        linestyle="--",
        linewidth=1.5,
        label="Equal allocation reference (12.5%)",
    )

    ax.set_title(
        "Risk Contribution by ETF — Equal-Weight Portfolio",
        fontsize=14,
        pad=14,
    )
    ax.set_xlabel("Contribution to Portfolio Risk (%)")
    ax.set_ylabel("ETF")
    ax.legend()
    ax.grid(axis="x", alpha=0.25)

    for bar, value in zip(bars, data["risk_share_pct"]):
        ax.text(
            value + 0.35,
            bar.get_y() + bar.get_height() / 2,
            f"{value:.2f}%",
            va="center",
            fontsize=9,
        )

    fig.text(
        0.5,
        0.015,
        "Finding: PSUBNKBEES contributes the largest risk share (24.07%), "
        "while Gold and Liquid ETFs contribute less than 0.5% each.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=(0, 0.06, 1, 1))

    output_path = OUTPUT_DIR / "risk_contributions.png"
    fig.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)

    print(f"Saved: {output_path}")


def plot_sensitivity() -> None:
    """Plot maximum-Sharpe Sharpe ratios across configurations."""

    data = pd.read_csv(SENSITIVITY_FILE)
    data = data[data["strategy"] == "max_sharpe"].copy()

    lookbacks = sorted(data["lookback"].unique())
    caps = sorted(data["cap"].unique())
    costs = sorted(data["cost_bps"].unique())

    fig, axes = plt.subplots(
        1,
        len(costs),
        figsize=(16, 6),
        sharey=True,
    )

    fig.subplots_adjust(
        left=0.09,
        right=0.88,
        bottom=0.19,
        top=0.79,
        wspace=0.12,
    )

    image = None

    for ax, cost in zip(axes, costs):
        subset = data[data["cost_bps"] == cost]

        matrix = (
            subset.pivot(
                index="lookback",
                columns="cap",
                values="Sharpe Ratio",
            )
            .reindex(index=lookbacks, columns=caps)
        )

        image = ax.imshow(
            matrix.values,
            aspect="auto",
            cmap="viridis",
        )

        ax.set_title(f"Transaction Cost: {cost:.0f} bps", pad=12)
        ax.set_xlabel("Maximum Weight Cap")

        ax.set_xticks(range(len(caps)))
        ax.set_xticklabels([f"{cap:.0%}" for cap in caps])

        ax.set_yticks(range(len(lookbacks)))
        ax.set_yticklabels([str(days) for days in lookbacks])

        for row in range(len(lookbacks)):
            for col in range(len(caps)):
                value = matrix.iloc[row, col]
                ax.text(
                    col,
                    row,
                    f"{value:.3f}",
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=9,
                )

    axes[0].set_ylabel("Lookback Window (Trading Days)")

    fig.suptitle(
        "Maximum-Sharpe Strategy — Sensitivity of Sharpe Ratio",
        fontsize=14,
        y=0.94,
    )

    # Dedicated colour-bar axis prevents overlap with the third panel.
    colorbar_axis = fig.add_axes([0.91, 0.23, 0.018, 0.48])

    colorbar = fig.colorbar(image, cax=colorbar_axis)
    colorbar.set_label("Sharpe Ratio")

    fig.text(
        0.48,
        0.055,
        "Finding: Sharpe ratios generally decline as transaction costs rise; "
        "the effect varies with lookback and portfolio weight cap.",
        ha="center",
        fontsize=9,
    )

    output_path = OUTPUT_DIR / "sensitivity_analysis.png"
    fig.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)

    print(f"Saved: {output_path}")


def main() -> None:
    """Generate both Session 26 figures."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for file_path in [RISK_FILE, SENSITIVITY_FILE]:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required analysis output not found: {file_path}"
            )

    plot_risk_contributions()
    plot_sensitivity()

    print("\nSession 26 figures generated successfully.")


if __name__ == "__main__":
    main()
