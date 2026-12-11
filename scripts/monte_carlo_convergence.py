
"""Compare Monte Carlo option prices across simulation sizes."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from portfolio_lab.config import load_config, risk_free_rate
from portfolio_lab.monte_carlo import monte_carlo_price
from portfolio_lab.options import black_scholes_price


ROOT = Path(__file__).resolve().parents[1]


def main():
    config = load_config()

    option_config = config["options"]

    spot = float(option_config["spot"])
    strike = float(option_config["strike"])
    maturity = float(option_config["maturity_years"])
    volatility = float(option_config["volatility"])
    path_counts = option_config["monte_carlo_paths"]
    seed = int(option_config["seed"])

    rate = risk_free_rate()

    option_type = "call"

    parameters = {
        "spot": spot,
        "strike": strike,
        "maturity": maturity,
        "rate": rate,
        "volatility": volatility,
        "option_type": option_type,
    }

    theoretical_price = black_scholes_price(**parameters)

    results = []

    print("\nMONTE CARLO OPTION PRICING")
    print("-" * 65)
    print(f"Option type: {option_type.upper()}")
    print(f"Spot price: {spot:.2f}")
    print(f"Strike price: {strike:.2f}")
    print(f"Maturity: {maturity:.2f} years")
    print(f"Volatility: {volatility:.2%}")
    print(f"Annual risk-free rate: {rate:.2%}")
    print(f"Black-Scholes reference price: {theoretical_price:.6f}")
    print("-" * 65)

    for n_paths in path_counts:
        result = monte_carlo_price(
            **parameters,
            n_paths=int(n_paths),
            seed=seed,
        )

        absolute_error = abs(
            result["price"] - theoretical_price
        )

        relative_error = (
            absolute_error / theoretical_price
            if theoretical_price != 0
            else 0.0
        )

        row = {
            "Simulation Paths": result["paths"],
            "Monte Carlo Price": result["price"],
            "Standard Error": result["standard_error"],
            "95% CI Lower": result["confidence_interval_low"],
            "95% CI Upper": result["confidence_interval_high"],
            "Black-Scholes Price": theoretical_price,
            "Absolute Error": absolute_error,
            "Relative Error": relative_error,
        }

        results.append(row)

        print(
            f"Paths: {result['paths']:>10,} | "
            f"Price: {result['price']:.6f} | "
            f"Std Error: {result['standard_error']:.6f} | "
            f"Absolute Error: {absolute_error:.6f}"
        )

    output_dir = ROOT / "reports" / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    results_df = pd.DataFrame(results)

    csv_path = output_dir / "monte_carlo_convergence.csv"
    results_df.to_csv(csv_path, index=False)

    plt.figure(figsize=(9, 5))

    plt.plot(
        results_df["Simulation Paths"],
        results_df["Monte Carlo Price"],
        marker="o",
        label="Monte Carlo estimate",
    )

    plt.axhline(
        theoretical_price,
        linestyle="--",
        label="Black-Scholes reference",
    )

    plt.xscale("log")
    plt.xlabel("Number of simulation paths")
    plt.ylabel("Option price")
    plt.title("Monte Carlo Pricing Convergence")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    chart_path = output_dir / "monte_carlo_convergence.png"
    plt.savefig(chart_path, dpi=200)
    plt.close()

    print("\nOUTPUT FILES")
    print(f"CSV: {csv_path}")
    print(f"Chart: {chart_path}")


if __name__ == "__main__":
    main()
