
"""Run the complete Quant Portfolio Lab analysis pipeline."""

from pathlib import Path
import subprocess
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PIPELINE = [
    "compare_backtest_strategies.py",
    "backtest_cost_scenarios.py",
    "bootstrap_sharpe.py",
    "covariance_stability.py",
    "risk_contribution_overview.py",
    "efficient_frontier.py",
    "sensitivity.py",
    "universe_overview.py",
    "drawdown_overview.py",
    "walk_forward.py",
    "monte_carlo_convergence.py",
    "compare_hedged_strategies.py",
]


def run_script(script_name: str) -> None:
    """Execute one project script and stop if it fails."""

    script_path = PROJECT_ROOT / "scripts" / script_name

    if not script_path.exists():
        raise FileNotFoundError(
            f"Script not found: {script_path}"
        )

    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_ROOT,
        check=True,
    )


def main() -> None:
    """Run all analyses and save reproducibility metadata."""

    price_file = (
        PROJECT_ROOT
        / "data"
        / "raw"
        / "indian_etf_prices_after_split_fix.csv"
    )

    if not price_file.exists():
        raise FileNotFoundError(
            f"Required frozen dataset not found: {price_file}"
        )

    print("=" * 70)
    print("QUANT PORTFOLIO LAB — REPRODUCIBLE ANALYSIS PIPELINE")
    print("=" * 70)
    print(f"Python interpreter: {sys.executable}")
    print(f"Frozen dataset: {price_file.name}")
    print(f"Analysis scripts: {len(PIPELINE)}")
    print("=" * 70)

    for number, script_name in enumerate(PIPELINE, start=1):
        print(
            f"\n[{number}/{len(PIPELINE)}] Running {script_name}",
            flush=True,
        )

        run_script(script_name)

        print(
            f"Completed: {script_name}",
            flush=True,
        )

    print("\nSaving reproducibility metadata...", flush=True)
    run_script("save_run_metadata.py")

    print("\n" + "=" * 70)
    print("PIPELINE AND METADATA COMPLETED SUCCESSFULLY")
    print("=" * 70)


if __name__ == "__main__":
    main()
