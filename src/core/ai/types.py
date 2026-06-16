from dataclasses import dataclass, field


@dataclass(frozen=True)
class VectorSearchResult:
    id: str
    score: float
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class EvaluationResult:
    score: float
    passed: bool
    details: dict[str, str | float | bool] = field(default_factory=dict)
