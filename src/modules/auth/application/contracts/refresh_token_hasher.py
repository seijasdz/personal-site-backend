from abc import ABC, abstractmethod

from modules.auth.domain.value_objects.refresh_token_hash import RefreshTokenHash


class RefreshTokenHasher(ABC):
    @abstractmethod
    def hash(self, refresh_token: str) -> RefreshTokenHash: ...

    @abstractmethod
    def verify(
        self,
        refresh_token: str,
        refresh_token_hash: RefreshTokenHash,
    ) -> bool: ...
