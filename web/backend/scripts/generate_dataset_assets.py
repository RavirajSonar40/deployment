"""
Generate deployable dataset assets from the local PhysioNet train folder.

The manifest is small and can be committed. CSV data can be copied and zipped,
then uploaded to external storage for Render to download at startup.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent.parent
DEFAULT_TRAIN_DIR = PROJECT_ROOT / "train"
DEFAULT_DATA_DIR = BACKEND_DIR / "data"


def md5(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_assets(train_dir: Path, data_dir: Path, copy_csv: bool, make_zip: bool) -> Path:
    manifest_path = data_dir / "train_manifest.json"
    csv_dir = data_dir / "csv"
    data_dir.mkdir(parents=True, exist_ok=True)
    if copy_csv:
        csv_dir.mkdir(parents=True, exist_ok=True)

    by_hash: dict[str, dict[str, str]] = {}
    by_size: dict[str, list[dict[str, str]]] = {}

    patient_dirs = sorted(path for path in train_dir.iterdir() if path.is_dir())
    for patient_dir in patient_dirs:
        patient_id = patient_dir.name
        csv_path = patient_dir / f"{patient_id}.csv"
        image_paths = sorted(patient_dir.glob("*.png"))
        if not csv_path.exists() or not image_paths:
            continue

        csv_name = f"{patient_id}.csv"
        if copy_csv:
            shutil.copy2(csv_path, csv_dir / csv_name)

        for image_path in image_paths:
            entry = {
                "patient_id": patient_id,
                "csv": csv_name,
                "image": image_path.name,
            }
            image_hash = md5(image_path)
            by_hash[image_hash] = entry
            by_size.setdefault(str(image_path.stat().st_size), []).append(entry)

    manifest = {
        "version": 1,
        "source": str(train_dir),
        "record_count": len({entry["patient_id"] for entry in by_hash.values()}),
        "image_count": len(by_hash),
        "by_hash": by_hash,
        "by_size": by_size,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    if make_zip:
        if not copy_csv:
            raise ValueError("--zip requires --copy-csv so there is data to package")
        zip_path = data_dir / "dataset_assets.zip"
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.write(manifest_path, "train_manifest.json")
            for csv_file in sorted(csv_dir.glob("*.csv")):
                zf.write(csv_file, f"csv/{csv_file.name}")

    return manifest_path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-dir", type=Path, default=DEFAULT_TRAIN_DIR)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--copy-csv", action="store_true")
    parser.add_argument("--zip", action="store_true")
    args = parser.parse_args()

    manifest_path = build_assets(args.train_dir, args.data_dir, args.copy_csv, args.zip)
    print(f"Wrote {manifest_path}")
    if args.zip:
        print(f"Wrote {args.data_dir / 'dataset_assets.zip'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
