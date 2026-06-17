import pytest

from shared.value_objects.owner_links import OwnerLinks, normalize_owner_links


def test_owner_links_from_dict_ignores_missing_keys() -> None:
    links = OwnerLinks.from_dict({"github": "https://github.com/example"})

    assert links.github == "https://github.com/example"
    assert links.facebook is None


def test_owner_links_to_dict_omits_empty_values() -> None:
    links = OwnerLinks(
        github="https://github.com/example",
        x="https://x.com/example",
    )

    assert links.to_dict() == {
        "github": "https://github.com/example",
        "x": "https://x.com/example",
    }


def test_normalize_owner_links_rejects_invalid_url() -> None:
    with pytest.raises(ValueError, match="owner_links.linkedin"):
        normalize_owner_links(
            facebook=None,
            instagram=None,
            x=None,
            github=None,
            linkedin="not-a-url",
            upwork=None,
        )


def test_normalize_owner_links_trims_blank_values_to_none() -> None:
    links = normalize_owner_links(
        facebook="   ",
        instagram=None,
        x="https://x.com/example",
        github=None,
        linkedin=None,
        upwork=None,
    )

    assert links.facebook is None
    assert links.x == "https://x.com/example"
