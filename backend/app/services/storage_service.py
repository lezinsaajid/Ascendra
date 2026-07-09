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

    def save_file(self, user_id: str, file_id: str, content: bytes, filename: str) -> str:
        """
        Save file to local directory and return relative path.
        """
        ext = Path(filename).suffix.lower()
        user_dir = self.user_directory(user_id)
        file_name = f"{file_id}{ext}"
        full_path = user_dir / file_name
        full_path.write_bytes(content)
        return f"{user_id}/{file_name}"

    def get_file_path(self, relative_path: str) -> Path:
        """
        Get absolute path of the file from relative path.
        """
        return self.base_dir / relative_path

    def delete_file(self, relative_path: str) -> None:
        """
        Safely delete file from local filesystem.
        """
        full_path = self.get_file_path(relative_path)
        if full_path.exists() and full_path.is_file():
            full_path.unlink()
