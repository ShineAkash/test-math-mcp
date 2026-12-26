"""
Local (stdio) entry point. Run with: uv run main.py
The tools live in src/math_server.py; Cloudflare Workers uses src/worker.py.
"""

from src.math_server import mcp

if __name__ == "__main__":
    mcp.run()
