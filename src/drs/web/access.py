"""Optional shared password for a hosted copy of the demo (HTTP Basic, any user name).

Off unless DRS_DEMO_PASSWORD is set, so local runs and tests are unchanged. The password lives in the
host's settings, never in the repo. /healthz stays open so the host can check the app is up.
"""
from __future__ import annotations

import base64
import binascii
import secrets

from starlette.responses import PlainTextResponse
from starlette.types import ASGIApp, Receive, Scope, Send

OPEN_PATHS = {"/healthz"}


class PasswordGate:
    def __init__(self, app: ASGIApp, password: str) -> None:
        self.app, self.password = app, password.encode()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and scope["path"] not in OPEN_PATHS and not self._allowed(scope):
            denied = PlainTextResponse("Dr S demo: password required", status_code=401,
                                       headers={"WWW-Authenticate": 'Basic realm="Dr S demo", charset="UTF-8"'})
            await denied(scope, receive, send)
            return
        await self.app(scope, receive, send)

    def _allowed(self, scope: Scope) -> bool:
        scheme, _, value = dict(scope["headers"]).get(b"authorization", b"").partition(b" ")
        if scheme.lower() != b"basic":
            return False
        try:
            _, _, password = base64.b64decode(value, validate=True).partition(b":")
        except (binascii.Error, ValueError):
            return False
        return secrets.compare_digest(password, self.password)
