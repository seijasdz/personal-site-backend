from modules.auth.domain.entities.session import Session
from modules.auth.domain.value_objects.refresh_token_hash import RefreshTokenHash
from modules.auth.infrastructure.database.session_model import SessionModel


class SessionMapper:
    @staticmethod
    def to_domain(model: SessionModel) -> Session:
        return Session(
            id=model.id,
            user_id=model.user_id,
            refresh_token_hash=RefreshTokenHash(model.refresh_token_hash),
            expires_at=model.expires_at,
            revoked_at=model.revoked_at,
            last_seen_at=model.last_seen_at,
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(entity: Session) -> SessionModel:
        return SessionModel(
            id=entity.id,
            user_id=entity.user_id,
            refresh_token_hash=entity.refresh_token_hash.value,
            expires_at=entity.expires_at,
            revoked_at=entity.revoked_at,
            last_seen_at=entity.last_seen_at,
            created_at=entity.created_at,
        )

    @staticmethod
    def update_model(model: SessionModel, entity: Session) -> None:
        model.user_id = entity.user_id
        model.refresh_token_hash = entity.refresh_token_hash.value
        model.expires_at = entity.expires_at
        model.revoked_at = entity.revoked_at
        model.last_seen_at = entity.last_seen_at
        model.created_at = entity.created_at
