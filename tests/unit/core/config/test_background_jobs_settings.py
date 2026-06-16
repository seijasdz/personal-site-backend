from tests.helpers.settings import make_test_settings


def test_settings_default_background_jobs_disabled() -> None:
    settings = make_test_settings()

    assert settings.background_jobs_enabled is False
