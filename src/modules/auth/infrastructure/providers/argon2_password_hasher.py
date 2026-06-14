from argon2 import PasswordHasher as Argon2PasswordHasherLib
from argon2 import Type
from argon2.exceptions import VerifyMismatchError

from modules.auth.application.contracts.password_hasher import PasswordHasher
from modules.auth.domain.value_objects.password_hash import PasswordHash


class Argon2idPasswordHasher(PasswordHasher):
    def __init__(self) -> None:
        self._hasher = Argon2PasswordHasherLib(
            time_cost=2,
            memory_cost=65536,
            parallelism=1,
            hash_len=32,
            salt_len=16,
            type=Type.ID,
        )

    def hash(self, password: str) -> PasswordHash:
        return PasswordHash(self._hasher.hash(password))

    def verify(self, password: str, password_hash: PasswordHash) -> bool:
        try:
            return self._hasher.verify(password_hash.value, password)
        except VerifyMismatchError:
            return False
