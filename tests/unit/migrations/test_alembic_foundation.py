from configparser import ConfigParser
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_alembic_ini_exists() -> None:
    assert (PROJECT_ROOT / "alembic.ini").is_file()


def test_alembic_ini_configures_migration_environment() -> None:
    parser = ConfigParser()
    parser.read(PROJECT_ROOT / "alembic.ini")

    assert parser.get("alembic", "script_location") == "migrations"
    assert not parser.has_option("alembic", "prepend_sys_path")


def test_migrations_env_py_exists() -> None:
    assert (PROJECT_ROOT / "migrations" / "env.py").is_file()


def test_migrations_script_template_exists() -> None:
    assert (PROJECT_ROOT / "migrations" / "script.py.mako").is_file()


def test_versions_directory_contains_identity_and_media_migrations() -> None:
    versions_dir = PROJECT_ROOT / "migrations" / "versions"

    assert versions_dir.is_dir()

    migration_files = sorted(
        path.name
        for path in versions_dir.iterdir()
        if path.suffix == ".py" and path.name != "__init__.py"
    )

    assert migration_files == [
        "7f3a2b1c9d04_identity_tables.py",
        "b2c4d6e8f0a1_media_assets_table.py",
    ]
