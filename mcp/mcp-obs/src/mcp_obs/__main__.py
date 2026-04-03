"""Entry point for running mcp_obs as a module: python -m mcp_obs."""
from __future__ import annotations

import asyncio

from mcp_obs.server import main

if __name__ == "__main__":
    asyncio.run(main())
