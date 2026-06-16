from contextvars import ContextVar, Token
from dataclasses import dataclass

_request_context: ContextVar["RequestContext | None"] = ContextVar(
    "request_context",
    default=None,
)


@dataclass(frozen=True)
class RequestContext:
    request_id: str
    correlation_id: str


def set_request_context(context: RequestContext) -> Token:
    return _request_context.set(context)


def reset_request_context(token: Token) -> None:
    _request_context.reset(token)


def get_request_context() -> RequestContext | None:
    return _request_context.get()


def clear_request_context() -> None:
    _request_context.set(None)
