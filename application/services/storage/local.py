import os
import re
import shutil
from pathlib import Path
from typing import BinaryIO


class LocalStorage:
    """Local filesystem implementation of the storage backend."""

    def __init__(self, base_path: str | Path = "data/uploads") -> None:
        self.base_path = Path(base_path).resolve()
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _get_path(self, document_id: str, suffix: str) -> Path:
        if not re.fullmatch(r"[a-fA-F0-9-]{36}", document_id):
            raise ValueError("Invalid document ID")

        if suffix != ".pdf":
            raise ValueError("Unsupported file extension")

        return self.base_path / f"{document_id}{suffix}"

    def save(
        self,
        document_id: str,
        source: BinaryIO,
        suffix: str,
    ) -> Path:
        destination = self._get_path(document_id, suffix)
        temporary = self.base_path / f".{document_id}.tmp"

        try:
            with temporary.open("xb") as target:
                shutil.copyfileobj(source, target)

            # Atomically create the destination without overwriting it.
            os.link(temporary, destination)
            return destination
        finally:
            temporary.unlink(missing_ok=True)

    def get_path(self, document_id: str, suffix: str) -> Path:
        """Return the path of an existing stored document."""
        path = self._get_path(document_id, suffix)

        if not path.is_file():
            raise FileNotFoundError("Stored document not found")

        return path

    def delete(self, document_id: str, suffix: str) -> None:
        path = self._get_path(document_id, suffix)
        path.unlink(missing_ok=True)
