from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from aiobotocore.session import get_session
from botocore.exceptions import ClientError

from core.config.settings import Settings
from core.storage.exceptions import (
    ObjectNotFoundError,
    StorageError,
    StorageOperationError,
)
from core.storage.storage_object import StorageObject
from core.storage.storage_port import StoragePort

_OBJECT_NOT_FOUND_CODES = frozenset({"404", "NoSuchKey", "NotFound"})


class MinioStorageProvider(StoragePort):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._session = get_session()

    async def initialize(self) -> None:
        async with self._client() as client:
            await self._ensure_bucket(client)

    async def put_object(
        self,
        storage_path: str,
        content: bytes,
        content_type: str,
    ) -> None:
        key = _normalize_storage_path(storage_path)
        async with self._client() as client:
            await self._ensure_bucket(client)
            try:
                await client.put_object(
                    Bucket=self._settings.storage_bucket,
                    Key=key,
                    Body=content,
                    ContentType=content_type,
                )
            except ClientError as error:
                raise _map_client_error(error, key) from error

    async def get_object(self, storage_path: str) -> StorageObject:
        key = _normalize_storage_path(storage_path)
        async with self._client() as client:
            try:
                response = await client.get_object(
                    Bucket=self._settings.storage_bucket,
                    Key=key,
                )
            except ClientError as error:
                raise _map_client_error(error, key) from error

            body = response["Body"]
            content_length = response.get("ContentLength")
            content_type = response.get("ContentType") or "application/octet-stream"

            try:
                content = await body.read()
            finally:
                body.close()

            return StorageObject(
                content=_stream_bytes(content),
                content_type=content_type,
                content_length=(
                    content_length if content_length is not None else len(content)
                ),
            )

    async def delete_object(self, storage_path: str) -> None:
        key = _normalize_storage_path(storage_path)
        async with self._client() as client:
            try:
                await client.delete_object(
                    Bucket=self._settings.storage_bucket,
                    Key=key,
                )
            except ClientError as error:
                raise _map_client_error(error, key) from error

    async def exists(self, storage_path: str) -> bool:
        key = _normalize_storage_path(storage_path)
        async with self._client() as client:
            try:
                await client.head_object(
                    Bucket=self._settings.storage_bucket,
                    Key=key,
                )
                return True
            except ClientError as error:
                error_code = _client_error_code(error)
                if error_code in _OBJECT_NOT_FOUND_CODES:
                    return False
                raise _map_client_error(error, key) from error

    @asynccontextmanager
    async def _client(self) -> AsyncIterator[Any]:
        async with self._session.create_client(
            "s3",
            endpoint_url=self._settings.storage_endpoint,
            aws_access_key_id=self._settings.storage_access_key,
            aws_secret_access_key=self._settings.storage_secret_key.get_secret_value(),
            region_name=self._settings.storage_region,
            use_ssl=self._settings.storage_use_ssl,
        ) as client:
            yield client

    async def _ensure_bucket(self, client: Any) -> None:
        bucket = self._settings.storage_bucket
        try:
            await client.head_bucket(Bucket=bucket)
        except ClientError as error:
            error_code = _client_error_code(error)
            if error_code not in {"404", "NoSuchBucket", "NotFound"}:
                raise StorageOperationError(
                    f"Failed to verify storage bucket {bucket!r}."
                ) from error
            await client.create_bucket(Bucket=bucket)


def create_storage_provider(settings: Settings) -> MinioStorageProvider:
    return MinioStorageProvider(settings)


async def _stream_bytes(
    content: bytes,
    chunk_size: int = 64 * 1024,
) -> AsyncIterator[bytes]:
    offset = 0
    while offset < len(content):
        yield content[offset : offset + chunk_size]
        offset += chunk_size


def _normalize_storage_path(storage_path: str) -> str:
    normalized = storage_path.strip().lstrip("/")
    if not normalized:
        raise ValueError("storage_path must not be empty")
    return normalized


def _client_error_code(error: ClientError) -> str:
    return str(error.response.get("Error", {}).get("Code", ""))


def _map_client_error(error: ClientError, storage_path: str) -> StorageError:
    if _client_error_code(error) in _OBJECT_NOT_FOUND_CODES:
        return ObjectNotFoundError(storage_path)
    return StorageOperationError(
        f"Storage operation failed for {storage_path!r}."
    )
