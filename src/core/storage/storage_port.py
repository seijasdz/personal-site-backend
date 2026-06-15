from abc import ABC, abstractmethod

from core.storage.storage_object import StorageObject


class StoragePort(ABC):
    @abstractmethod
    async def put_object(
        self,
        storage_path: str,
        content: bytes,
        content_type: str,
    ) -> None: ...

    @abstractmethod
    async def get_object(self, storage_path: str) -> StorageObject: ...

    @abstractmethod
    async def delete_object(self, storage_path: str) -> None: ...

    @abstractmethod
    async def exists(self, storage_path: str) -> bool: ...
