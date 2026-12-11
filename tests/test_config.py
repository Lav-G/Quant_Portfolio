
import pytest

from portfolio_lab.config import load_config, risk_free_rate


def test_load_project_config():
    config = load_config()

    assert config["project"]["name"] == "Quant Portfolio Lab"
    assert config["project"]["currency"] == "INR"


def test_risk_free_rate():
    assert risk_free_rate() == pytest.approx(0.0831)


def test_load_custom_config(tmp_path):
    config_file = tmp_path / "test_config.yaml"

    config_file.write_text(
        """
project:
  name: Test Project
  currency: INR
risk:
  risk_free_rate: 0.05
""",
        encoding="utf-8",
    )

    config = load_config(config_file)

    assert config["project"]["name"] == "Test Project"
    assert config["risk"]["risk_free_rate"] == 0.05


def test_missing_config_raises_error(tmp_path):
    missing_file = tmp_path / "missing.yaml"

    with pytest.raises(FileNotFoundError):
        load_config(missing_file)
