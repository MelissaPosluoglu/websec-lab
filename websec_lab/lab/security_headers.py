from collections.abc import Awaitable, Callable

from fastapi import Request, Response


SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": "frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
}


async def add_security_headers(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Apply the lab's security header policy."""

    response = await call_next(request)

    for name, value in SECURITY_HEADERS.items():
        response.headers[name] = value

    return response