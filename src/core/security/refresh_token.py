import secrets


class RefreshTokenGenerator:
    @staticmethod
    def generate(*, byte_length: int = 32) -> str:
        if byte_length <= 0:
            raise ValueError("byte_length must be a positive integer")
        return secrets.token_urlsafe(byte_length)
