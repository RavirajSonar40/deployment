import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from services.dataset_lookup import DatasetLookup


def _write_csv(path: Path):
    pd.DataFrame(
        {
            "I": [0.1, 0.2],
            "II": [1.1, 1.2],
            "III": [2.1, 2.2],
        }
    ).to_csv(path, index=False)


class DatasetLookupTests(unittest.TestCase):
    def test_matches_uploaded_image_by_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            uploaded = root / "input.png"
            uploaded.write_bytes(b"known dataset image")
            image_hash = hashlib.md5(uploaded.read_bytes()).hexdigest()

            csv_dir = root / "csv"
            csv_dir.mkdir()
            _write_csv(csv_dir / "patient-a.csv")

            manifest = root / "manifest.json"
            manifest.write_text(
                json.dumps(
                    {
                        "version": 1,
                        "by_size": {},
                        "by_hash": {
                            image_hash: {"patient_id": "patient-a", "csv": "patient-a.csv"}
                        },
                    }
                )
            )

            lookup = DatasetLookup(manifest_path=manifest, csv_dir=csv_dir)

            result = lookup.load_matching_leads(uploaded)

            self.assertEqual(result["I"], [0.1, 0.2])
            self.assertEqual(result["II"], [1.1, 1.2])
            self.assertEqual(result["II-rhythm"], [1.1, 1.2])
            self.assertEqual(result["aVR"], [0.0, 0.0])

    def test_rejects_unknown_upload(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            uploaded = root / "input.png"
            uploaded.write_bytes(b"not in dataset")

            csv_dir = root / "csv"
            csv_dir.mkdir()
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"version": 1, "by_size": {}, "by_hash": {}}))

            lookup = DatasetLookup(manifest_path=manifest, csv_dir=csv_dir)

            self.assertIsNone(lookup.load_matching_leads(uploaded))


if __name__ == "__main__":
    unittest.main()
