from modules.auth.domain.entities.user import User
from modules.auth.domain.value_objects.display_name import DisplayName
from modules.auth.domain.value_objects.email import Email
from modules.auth.domain.value_objects.password_hash import PasswordHash
from modules.auth.infrastructure.database.user_model import UserModel


class UserMapper:
    @staticmethod
    def to_domain(model: UserModel) -> User:
        return User(
            id=model.id,
            email=Email(model.email),
            display_name=DisplayName(model.display_name),
            password_hash=PasswordHash(model.password_hash),
            role=model.role,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: User) -> UserModel:
        return UserModel(
            id=entity.id,
            email=entity.email.value,
            display_name=entity.display_name.value,
            password_hash=entity.password_hash.value,
            role=entity.role,
            is_active=entity.is_active,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    @staticmethod
    def update_model(model: UserModel, entity: User) -> None:
        model.email = entity.email.value
        model.display_name = entity.display_name.value
        model.password_hash = entity.password_hash.value
        model.role = entity.role
        model.is_active = entity.is_active
        model.created_at = entity.created_at
        model.updated_at = entity.updated_at
