"""Cloudflare Workers entry point: serves the MCP server over HTTP at /mcp.

Every request must send: Authorization: Bearer <MCP_AUTH_TOKEN>
"""

import hmac

from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecuritySettings
from workers import asgi

from math_server import mcp

# Host checks are meant for servers on localhost; the bearer token protects this one.
SECURITY = TransportSecuritySettings(enable_dns_rebinding_protection=False)


async def reply(send, status, message, extra_headers=()):
    headers = [(b"content-type", b"text/plain"), *extra_headers]
    await send({"type": "http.response.start", "status": status, "headers": headers})
    await send({"type": "http.response.body", "body": message})


async def app(scope, receive, send):
    if scope["type"] == "lifespan":
        while True:
            event = (await receive())["type"]
            await send({"type": event + ".complete"})
            if event == "lifespan.shutdown":
                return
    if scope["type"] != "http":
        return

    token = getattr(scope["env"], "MCP_AUTH_TOKEN", None)
    if not token:
        # Fail closed: never serve the tools without a configured secret.
        return await reply(send, 500, b"MCP_AUTH_TOKEN is not set")

    scheme, _, supplied = dict(scope["headers"]).get(b"authorization", b"").partition(b" ")
    if scheme.lower() != b"bearer" or not hmac.compare_digest(supplied, str(token).encode()):
        return await reply(send, 401, b"Unauthorized", [(b"www-authenticate", b"Bearer")])

    if scope["path"] != "/mcp":
        return await reply(send, 404, b"Not found")

    # A session manager can only be run once, so each request gets its own.
    manager = StreamableHTTPSessionManager(
        app=mcp._mcp_server, json_response=True, stateless=True, security_settings=SECURITY
    )
    async with manager.run():
        await manager.handle_request(scope, receive, send)


Default = asgi.entrypoint(app)
