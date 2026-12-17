"""Command line entry points for the voicenotes backend.

Exposed as the ``serve`` console script (run with ``uv run serve``).
"""

import argparse


def serve():
    """Start the API server."""
    parser = argparse.ArgumentParser(
        prog="serve",
        description="Start the voicenotes backend service",
    )
    parser.add_argument("--host", default="0.0.0.0", help="bind address")
    parser.add_argument("--port", type=int, default=8000, help="bind port")
    parser.add_argument(
        "--reload",
        action="store_true",
        help="auto-reload on code changes (development only)",
    )
    args = parser.parse_args()

    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )
