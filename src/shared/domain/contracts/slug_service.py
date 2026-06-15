from abc import ABC, abstractmethod

from shared.value_objects.slug import Slug


class SlugService(ABC):
    @abstractmethod
    def normalize(self, text: str) -> Slug:
        """Normalize arbitrary text into a validated slug."""

    @abstractmethod
    def generate_from_text(self, text: str) -> Slug:
        """Generate a slug candidate from source text."""
