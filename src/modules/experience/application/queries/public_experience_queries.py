from dataclasses import dataclass


@dataclass(frozen=True)
class ListPublicExperiencesQuery:
    page: int
    page_size: int
