from uuid import UUID


def build_media_storage_path(media_id: UUID, filename: str) -> str:
    normalized_filename = filename.strip().lstrip("/")
    return f"media/{media_id}/{normalized_filename}"
