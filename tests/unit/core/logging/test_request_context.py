from core.logging.request_context import (
    RequestContext,
    get_request_context,
    reset_request_context,
    set_request_context,
)


def test_request_context_can_be_set_and_read() -> None:
    token = set_request_context(
        RequestContext(request_id="req-1", correlation_id="corr-1")
    )

    context = get_request_context()

    assert context is not None
    assert context.request_id == "req-1"
    assert context.correlation_id == "corr-1"

    reset_request_context(token)
    assert get_request_context() is None
