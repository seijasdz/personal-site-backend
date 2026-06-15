class StorageError(Exception):
    """Base exception for cross-cutting object storage concerns."""


class ObjectNotFoundError(StorageError):
    """Raised when a requested storage object does not exist."""

    def __init__(self, storage_path: str) -> None:
        self.storage_path = storage_path
        super().__init__(f"Storage object not found: {storage_path!r}")


class StorageOperationError(StorageError):
    """Raised when an object storage operation fails unexpectedly."""
