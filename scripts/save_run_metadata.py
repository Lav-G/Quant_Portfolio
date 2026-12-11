
"""Save configuration, environment, and output checksums for a pipeline run."""

from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import platform
import shutil
import sys

from portfolio_lab.config import load_config


ROOT = Path(__file__).resolve().parents[1]
CONFIG_FILE = ROOT / "configs" / "project.yaml"
OUTPUT_DIR = ROOT / "reports" / "output"
DATA_FILE = ROOT / "data" / "raw" / "indian_etf_prices_after_split_fix.csv"

CONFIG_SNAPSHOT = OUTPUT_DIR / "run_config.yaml"
METADATA_FILE = OUTPUT_DIR / "run_metadata.json"


def sha256_file(path: Path) -> str:
    """Calculate a file's SHA-256 checksum."""

    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def main() -> None:
    """Save the run configuration and reproducibility metadata."""

    if not CONFIG_FILE.exists():
        raise FileNotFoundError(CONFIG_FILE)

    if not DATA_FILE.exists():
        raise FileNotFoundError(DATA_FILE)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Validate that the project configuration can be loaded.
    load_config()

    # Preserve the exact configuration used for this run.
    shutil.copy2(CONFIG_FILE, CONFIG_SNAPSHOT)

    commit_hash = input(
        "Enter GitHub commit SHA (or press Enter if not committed yet): "
    ).strip()

    if not commit_hash:
        commit_hash = "not_recorded"

    output_files = sorted(
        path
        for path in OUTPUT_DIR.iterdir()
        if path.is_file()
        and path.name not in {
            METADATA_FILE.name,
            "output_checksums.json",
        }
    )

    checksums = {
        str(path.relative_to(ROOT)): sha256_file(path)
        for path in output_files
    }

    checksums[str(DATA_FILE.relative_to(ROOT))] = sha256_file(DATA_FILE)
    checksums[str(CONFIG_FILE.relative_to(ROOT))] = sha256_file(CONFIG_FILE)

    checksum_file = OUTPUT_DIR / "output_checksums.json"
    checksum_file.write_text(
        json.dumps(checksums, indent=4),
        encoding="utf-8",
    )

    metadata = {
        "project": "Quant Portfolio Lab",
        "run_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version,
        "platform": platform.platform(),
        "dataset": str(DATA_FILE.relative_to(ROOT)),
        "dataset_sha256": sha256_file(DATA_FILE),
        "configuration_snapshot": str(
            CONFIG_SNAPSHOT.relative_to(ROOT)
        ),
        "configuration_sha256": sha256_file(CONFIG_FILE),
        "github_commit_sha": commit_hash,
        "analysis_output_count": len(output_files),
        "checksums_file": str(
            checksum_file.relative_to(ROOT)
        ),
    }

    METADATA_FILE.write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8",
    )

    print("\nRUN METADATA SAVED")
    print("=" * 55)
    print(f"Configuration: {CONFIG_SNAPSHOT}")
    print(f"Metadata: {METADATA_FILE}")
    print(f"Checksums: {checksum_file}")
    print(f"Commit SHA: {commit_hash}")
    print(f"Files checksummed: {len(checksums)}")


if __name__ == "__main__":
    main()
