from pathlib import Path
from typing import BinaryIO, Protocol


class StorageBackend(Protocol):
    """Contract for document storage implementations."""

    def save(
        self,
        document_id: str,
        source: BinaryIO,
        suffix: str,
    ) -> Path:
        """Store a document and return its storage path."""

    def delete(self, document_id: str, suffix: str) -> None:
        """Delete a stored document."""