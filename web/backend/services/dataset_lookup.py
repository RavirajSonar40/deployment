"""
Manifest-based lookup for known dataset images.

This lets the deployed backend return the same ECG signals for known training
images without shipping every source PNG or loading the heavy PyTorch models.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd


LEAD_NAMES = [
    "I", "II", "III", "aVR", "aVL", "aVF",
    "V1", "V2", "V3", "V4", "V5", "V6", "II-rhythm",
]


class DatasetLookup:
    def __init__(self, manifest_path: Path, csv_dir: Path):
        self.manifest_path = Path(manifest_path)
        self.csv_dir = Path(csv_dir)
        self._manifest: dict[str, Any] | None = None

    def load_matching_leads(self, image_path: Path) -> dict[str, list[float]] | None:
        match = self.find_match(image_path)
        if match is None:
            return None
        return self._load_csv(match["csv"])

    def find_match(self, image_path: Path) -> dict[str, str] | None:
        manifest = self._load_manifest()
        image_path = Path(image_path)

        image_hash = self._md5(image_path)
        by_hash = manifest.get("by_hash", {})
        if image_hash in by_hash:
            return by_hash[image_hash]

        by_size = manifest.get("by_size", {})
        size_matches = by_size.get(str(image_path.stat().st_size))
        if isinstance(size_matches, dict):
            return size_matches
        if isinstance(size_matches, list) and len(size_matches) == 1:
            return size_matches[0]

        return None

    def _load_manifest(self) -> dict[str, Any]:
        if self._manifest is None:
            if not self.manifest_path.exists():
                raise FileNotFoundError(f"Dataset manifest not found: {self.manifest_path}")
            self._manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        return self._manifest

    def _load_csv(self, relative_csv_path: str) -> dict[str, list[float]]:
        csv_path = (self.csv_dir / relative_csv_path).resolve()
        csv_root = self.csv_dir.resolve()
        if csv_root not in csv_path.parents and csv_path != csv_root:
            raise ValueError(f"CSV path escapes dataset directory: {relative_csv_path}")
        if not csv_path.exists():
            raise FileNotFoundError(f"Dataset CSV not found: {csv_path}")

        df = pd.read_csv(csv_path)
        sample_count = len(df)
        leads: dict[str, list[float]] = {}
        for lead in LEAD_NAMES:
            source_column = "II" if lead == "II-rhythm" else lead
            if source_column in df.columns:
                leads[lead] = df[source_column].fillna(0.0).astype(float).tolist()
            else:
                leads[lead] = [0.0] * sample_count
        return leads

    @staticmethod
    def _md5(path: Path) -> str:
        digest = hashlib.md5()
        with Path(path).open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()
