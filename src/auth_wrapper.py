"""Auth wrapper — rejects requests at the composition root boundary."""

import json

BEARER_PREFIX = "Bearer "


def _unauthorized():
    """Return the 401 response used for every rejection."""
    return {"statusCode": 401, "body": json.dumps({"error": "Unauthorized"})}


def build_auth_wrapper(handler, verify_token):
    """Return an event handler that rejects unauthenticated requests."""

    def wrapped(event):
        auth_header = event.get("headers", {}).get("Authorization")
        if auth_header is None:
            return _unauthorized()
        token = auth_header.removeprefix(BEARER_PREFIX)
        if not verify_token(token):
            return _unauthorized()
        return handler(event)

    return wrapped
