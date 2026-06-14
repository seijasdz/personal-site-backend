import hashlib
import secrets

from modules.auth.application.contracts.refresh_token_hasher import RefreshTokenHasher
from modules.auth.domain.value_objects.refresh_token_hash import RefreshTokenHash


class Sha256RefreshTokenHasher(RefreshTokenHasher):
    def hash(self, refresh_token: str) -> RefreshTokenHash:
        digest = hashlib.sha256(refresh_token.encode("utf-8")).hexdigest()
        return RefreshTokenHash(digest)

    def verify(self, refresh_token: str, refresh_token_hash: RefreshTokenHash) -> bool:
        candidate = self.hash(refresh_token)
        return secrets.compare_digest(candidate.value, refresh_token_hash.value)
