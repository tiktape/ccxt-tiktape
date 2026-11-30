"""Shared helper: read the TikTape API key or explain where to get one."""

import os
import sys

GET_KEY_URL = "https://tiktape.xyz/start?plan=monthly&utm_source=github&utm_medium=example&utm_campaign=ccxt-tiktape-examples"


def api_key() -> str:
    key = os.environ.get("TIKTAPE_API_KEY", "").strip()
    if not key:
        sys.exit(f"Set TIKTAPE_API_KEY first. Get a key (1 month free, then USD 19/month): {GET_KEY_URL}")
    return key
