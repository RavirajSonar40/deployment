"""
Prepare dataset assets on Render.

Set DATASET_ASSET_ZIP_URL to a zip containing:
  train_manifest.json
  csv/<patient>.csv
"""
from __future__ import annotations

import os
import sys
import urllib.request
import zipfile
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", str(BACKEND_DIR / "data")))
MANIFEST_PATH = Path(os.getenv("DATASET_MANIFEST_PATH", str(DATA_DIR / "train_manifest.json")))
CSV_DIR = Path(os.getenv("DATASET_CSV_DIR", str(DATA_DIR / "csv")))
ZIP_URL = os.getenv("DATASET_ASSET_ZIP_URL", "").strip()


def has_assets() -> bool:
    return MANIFEST_PATH.exists() and CSV_DIR.exists() and any(CSV_DIR.glob("*.csv"))


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if has_assets():
        print("Dataset assets already available.")
        return 0

    if not ZIP_URL:
        print(
            "Dataset assets are missing and DATASET_ASSET_ZIP_URL is not set. "
            "Set it to a downloadable dataset_assets.zip URL.",
            file=sys.stderr,
        )
        return 1

    zip_path = DATA_DIR / "dataset_assets.zip"
    print(f"Downloading dataset assets from {ZIP_URL}")
    urllib.request.urlretrieve(ZIP_URL, zip_path)

    print(f"Extracting {zip_path}")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(DATA_DIR)

    if not has_assets():
        print(
            "Dataset zip extracted, but required train_manifest.json and csv/*.csv were not found.",
            file=sys.stderr,
        )
        return 1

    print("Dataset assets ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
