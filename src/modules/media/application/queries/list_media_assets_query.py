from dataclasses import dataclass


@dataclass(frozen=True)
class ListMediaAssetsQuery:
    page: int
    page_size: int
