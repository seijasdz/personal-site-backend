from datetime import UTC, datetime

from tests.unit.auth.conftest import UserFactory

from modules.auth.domain.enums.user_role import UserRole
from modules.auth.infrastructure.database.user_model import UserModel
from modules.auth.infrastructure.mappers.user_mapper import UserMapper


def test_user_mapper_to_domain_maps_all_fields() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    user = UserFactory.create(
        email="mapper@example.com",
        display_name="Mapper User",
        role=UserRole.SUPERADMIN,
        created_at=created_at,
    )
    model = UserMapper.to_model(user)

    domain = UserMapper.to_domain(model)

    assert domain.id == user.id
    assert domain.email.value == "mapper@example.com"
    assert domain.display_name.value == "Mapper User"
    assert domain.password_hash.value == "hashed-password"
    assert domain.role is UserRole.SUPERADMIN
    assert domain.is_active is True
    assert domain.created_at == created_at
    assert domain.updated_at == created_at


def test_user_mapper_update_model_applies_entity_state() -> None:
    user = UserFactory.build(is_active=True, role=UserRole.EDITOR)
    model = UserModel(
        id=user.id,
        email="old@example.com",
        display_name="Old Name",
        password_hash="old-hash",
        role=UserRole.ADMIN,
        is_active=False,
        created_at=user.created_at,
        updated_at=user.created_at,
    )
    updated_at = datetime(2026, 2, 1, tzinfo=UTC)
    user.assign_role(UserRole.SUPERADMIN, at=updated_at)
    user.deactivate(at=updated_at)

    UserMapper.update_model(model, user)

    assert model.email == user.email.value
    assert model.display_name == user.display_name.value
    assert model.password_hash == user.password_hash.value
    assert model.role is UserRole.SUPERADMIN
    assert model.is_active is False
    assert model.updated_at == updated_at
