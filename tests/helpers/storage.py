from core.storage.storage_object import StorageObject


async def read_storage_object(storage_object: StorageObject) -> bytes:
    chunks: list[bytes] = []
    async for chunk in storage_object.content:
        chunks.append(chunk)
    return b"".join(chunks)
