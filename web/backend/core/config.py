"""
Backend configuration — environment-based settings.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _env_bool(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


def _env_list(name: str, default: str) -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]

class Settings:
    HOST: str = os.getenv("BACKEND_HOST", "0.0.0.0")
    PORT: int = int(os.getenv("BACKEND_PORT", "8000"))
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    OUTPUT_DIR: Path = BASE_DIR / "outputs"
    DATA_DIR: Path = BASE_DIR / "data"
    DATASET_ONLY_MODE: bool = _env_bool("DATASET_ONLY_MODE")
    DATASET_MANIFEST_PATH: Path = Path(
        os.getenv("DATASET_MANIFEST_PATH", str(DATA_DIR / "train_manifest.json"))
    )
    DATASET_CSV_DIR: Path = Path(os.getenv("DATASET_CSV_DIR", str(DATA_DIR / "csv")))
    # Path to the existing ML pipeline (relative to repo root)
    PIPELINE_ROOT: Path = BASE_DIR.parent.parent
    TRAIN_DIR: Path = PIPELINE_ROOT / "train"
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50 MB
    ALLOWED_EXTENSIONS: set = {".png", ".jpg", ".jpeg"}
    CORS_ORIGINS: list = _env_list(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    )

    def __init__(self):
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        self.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)

settings = Settings()
