from dataclasses import dataclass


@dataclass(frozen=True)
class SeoMeta:
    title: str = ""
    description: str = ""
    keywords: str = ""
    og_image: str = ""
