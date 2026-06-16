from dataclasses import dataclass


@dataclass(frozen=True)
class CallToAction:
    label: str = ""
    url: str = ""
    target: str = ""
