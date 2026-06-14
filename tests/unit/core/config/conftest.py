from collections.abc import Iterator

import pytest

from tests.helpers.settings import clear_test_settings_cache


@pytest.fixture(autouse=True)
def reset_test_settings_cache() -> Iterator[None]:
    clear_test_settings_cache()
    yield
    clear_test_settings_cache()
