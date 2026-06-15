import hashlib


def compute_media_checksum(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()
