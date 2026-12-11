
"""Central project configuration loaded from configs/project.yaml."""

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "project.yaml"


@lru_cache(maxsize=4)
def _load_cached(path_text: str, modified_ns: int) -> dict[str, Any]:
    path = Path(path_text)

    with path.open("r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)

    if not isinstance(config, dict):
        raise ValueError(
            f"Configuration must be a YAML mapping: {path}"
        )

    return config


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    """Load project YAML configuration."""
    config_path = Path(path) if path is not None else DEFAULT_CONFIG_PATH

    if not config_path.is_absolute():
        config_path = PROJECT_ROOT / config_path

    if not config_path.is_file():
        raise FileNotFoundError(
            f"Project configuration not found: {config_path}"
        )

    return _load_cached(
        str(config_path.resolve()),
        config_path.stat().st_mtime_ns,
    )


def risk_free_rate() -> float:
    """Return the annual risk-free rate from project configuration."""
    value = float(load_config()["risk"]["risk_free_rate"])

    if not 0.0 <= value < 1.0:
        raise ValueError(
            "Configured annual risk-free rate must be in [0, 1)."
        )

    return value
