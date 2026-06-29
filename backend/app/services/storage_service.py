"""Storage abstraction for Resume Vault and future document modules."""

from pathlib import Path


class StorageService:
    """
    Local filesystem storage for V1.

    Business logic should depend on this interface so we can swap
    to S3/cloud storage later without changing services.
    """

    def __init__(self, base_dir: str) -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def user_directory(self, user_id: str) -> Path:
        path = self.base_dir / user_id
        path.mkdir(parents=True, exist_ok=True)
        return path
