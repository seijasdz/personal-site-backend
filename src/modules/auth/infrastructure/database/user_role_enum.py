from sqlalchemy import Enum as SAEnum

from modules.auth.domain.enums.user_role import UserRole

user_role_enum_type = SAEnum(
    UserRole,
    name="user_role_enum",
    values_callable=lambda enum_cls: [member.value for member in enum_cls],
    create_constraint=True,
    native_enum=True,
    create_type=False,
)
