import os
import shutil
from pathlib import Path
from datetime import datetime


class FileService:
    def __init__(self, root: str = "storage"):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def unique_path(self, folder: str, extension: str) -> Path:
        target = self.root / folder
        target.mkdir(parents=True, exist_ok=True)
        stamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
        return target / f"{stamp}.{extension.lstrip('.')}"

    def cleanup_old(self, days: int = 2) -> int:
        cutoff = datetime.now().timestamp() - days * 86400
        removed = 0
        for path in self.root.rglob("*"):
            if path.is_file() and path.stat().st_mtime < cutoff:
                path.unlink(missing_ok=True)
                removed += 1
        return removed

    @staticmethod
    def validate_upload(path: str, allowed: set[str], max_mb: int) -> bool:
        file = Path(path)
        if not file.is_file() or file.stat().st_size > max_mb * 1024 * 1024:
            return False
        return file.suffix.lower().lstrip(".") in allowed
