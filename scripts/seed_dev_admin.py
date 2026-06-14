"""Local development utility for seeding the first administrative user."""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from core.config import load_settings
from core.security.clock import SystemClock
from core.uuid7 import uuid7
from infra.bootstrap.auth import build_user_repository, get_password_hasher
from infra.database.session import create_session_factory
from modules.auth.domain.entities.user import User
from modules.auth.domain.enums.user_role import UserRole
from modules.auth.domain.value_objects.display_name import DisplayName
from modules.auth.domain.value_objects.email import Email

_PROJECT_ROOT = Path(__file__).resolve().parents[1]

def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        print(f"Error: {name} must be set.", file=sys.stderr)
        sys.exit(1)
    return value


def _resolve_role() -> UserRole:
    role_value = os.environ.get("SEED_ADMIN_ROLE", UserRole.SUPERADMIN.value).strip()
    try:
        return UserRole(role_value)
    except ValueError:
        valid_roles = ", ".join(role.value for role in UserRole)
        print(
            f"Error: SEED_ADMIN_ROLE must be one of: {valid_roles}.",
            file=sys.stderr,
        )
        sys.exit(1)


async def seed_dev_admin() -> None:
    load_settings()

    email = Email(_required_env("SEED_ADMIN_EMAIL"))
    password = _required_env("SEED_ADMIN_PASSWORD")
    display_name = DisplayName(
        os.environ.get("SEED_ADMIN_DISPLAY_NAME", "Dev Admin").strip()
    )
    role = _resolve_role()

    password_hasher = get_password_hasher()
    session_factory = create_session_factory()
    clock = SystemClock()

    async with session_factory() as session:
        user_repository = build_user_repository(session)
        existing_user = await user_repository.get_by_email(email)
        if existing_user is not None:
            print(f"Admin user already exists for {email.value}; skipping.")
            return

        user = User.create(
            id=uuid7(),
            email=email,
            display_name=display_name,
            password_hash=password_hasher.hash(password),
            role=role,
            created_at=clock.now(),
        )
        await user_repository.save(user)
        await session.commit()

    print(f"Created {role.value} user {email.value}.")


def main() -> None:
    load_dotenv(_PROJECT_ROOT / ".env")
    asyncio.run(seed_dev_admin())


if __name__ == "__main__":
    main()
