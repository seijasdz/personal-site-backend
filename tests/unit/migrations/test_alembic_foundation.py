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
        "c3d5e7f9a1b2_technologies_table.py",
        "d4e6f8a0b2c3_services_table.py",
        "e5f7a9b1c3d4_experience_entries_tables.py",
        "f6a8b0c2d4e5_certifications_tables.py",
        "g7b9c1d3e5f6_projects_tables.py",
        "h8c0d2e4f6a7_blog_tables.py",
        "i9d1e3f5a7b8_architecture_tables.py",
        "j0a1b2c3d4e5_ai_showcase_tables.py",
        "k1a2b3c4d5e6_remove_publish_at_from_phase5_content.py",
        "l2b3c4d5e6f7_configuration_tables.py",
        "m3c4d5e6f7a8_restore_publish_at_on_phase5_content.py",
        "n4d5e6f7a8b9_blog_post_tags_tag_cascade.py",
        "o5e6f7a8b9c0_blog_posts_category_cascade.py",
        "p6f7a8b9c0d1_media_publication_status.py",
        "q7a8b9c0d1e2_site_settings_owner_media_id.py",
        "r8b9c0d1e2f3_site_settings_owner_links.py",
        "s9c0d1e2f3a4_certifications_badge_key.py",
        "t0d1e2f3a4b5_certifications_badge_image_url.py",
        "u1e2f3a4b5c6_project_schema_v2.py",
        "v2f3a4b5c6d7_remove_services_table.py",
        "w3a4b5c6d7e8_remove_architecture_tables.py",
        "x4a5b6c7d8e9_remove_ai_showcase_tables.py",
    ]
