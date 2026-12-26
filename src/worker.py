"""Cloudflare Workers entry point: serves the MCP server over HTTP at /mcp.

Every request must send: Authorization: Bearer <MCP_AUTH_TOKEN>
"""

import hmac

from workers import asgi

from math_server import mcp

# Stateless: Workers does not guarantee that two requests reach the same instance.
mcp_app = mcp.http_app(path="/mcp", stateless_http=True, json_response=True)


async def reply(send, status, message, extra_headers=()):
    headers = [(b"content-type", b"text/plain"), *extra_headers]
    await send({"type": "http.response.start", "status": status, "headers": headers})
    await send({"type": "http.response.body", "body": message})


async def app(scope, receive, send):
    if scope["type"] == "lifespan":
        return await mcp_app(scope, receive, send)
    if scope["type"] != "http":
        return

    token = getattr(scope["env"], "MCP_AUTH_TOKEN", None)
    if not token:
        # Fail closed: never serve the tools without a configured secret.
        return await reply(send, 500, b"MCP_AUTH_TOKEN is not set")

    scheme, _, supplied = dict(scope["headers"]).get(b"authorization", b"").partition(b" ")
    if scheme.lower() != b"bearer" or not hmac.compare_digest(supplied, str(token).encode()):
        return await reply(send, 401, b"Unauthorized", [(b"www-authenticate", b"Bearer")])

    await mcp_app(scope, receive, send)


Default = asgi.entrypoint(app)
