"""Bounded retries and short-lived caching for public market lists."""

import asyncio
import logging
from collections import OrderedDict
from copy import deepcopy
from time import monotonic

import httpx

logger = logging.getLogger(__name__)
RETRYABLE = {429, 500, 502, 503, 504}
CACHE_TTL = 30.0
CACHE_SIZE = 32
_cache = OrderedDict()


async def fetch_json(url, params):
    """Retry a transient error once; do not retry permanent client errors."""
    async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=5.0)) as client:
        for attempt in range(2):
            delay = 0.5
            try:
                response = await client.get(url, params=params)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as error:
                if attempt or error.response.status_code not in RETRYABLE:
                    raise
                retry_after = error.response.headers.get("Retry-After")
                if retry_after:
                    # Respect longer upstream cooldowns rather than blocking
                    # the request or sending another premature request.
                    if not retry_after.isdigit() or int(retry_after) > 2:
                        raise
                    delay = max(delay, int(retry_after))
                logger.warning("Market provider returned HTTP %s; retrying", error.response.status_code)
            except httpx.TransportError as error:
                if attempt:
                    raise
                logger.warning("Market provider transport error; retrying: %s", type(error).__name__)
            await asyncio.sleep(delay)


async def cached_markets(provider, limit, loader):
    """Cache successful nonempty market lists; never serve expired prices."""
    key = (provider, limit)
    entry = _cache.get(key)
    if entry is not None:
        expires, markets = entry
        if monotonic() < expires:
            _cache.move_to_end(key)
            return deepcopy(markets)
        _cache.pop(key, None)

    markets = await loader()
    if markets:
        _cache[key] = (monotonic() + CACHE_TTL, deepcopy(markets))
        _cache.move_to_end(key)
        while len(_cache) > CACHE_SIZE:
            _cache.popitem(last=False)
    return markets
