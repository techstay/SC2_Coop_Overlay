"""Modern HTTP client utilities built on `httpx` (sync & async)."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

DEFAULT_TIMEOUT = httpx.Timeout(10.0, connect=5.0)
DEFAULT_HEADERS = {"User-Agent": "SC2-Coop-Overlay/2.48"}

_sync_client: httpx.Client | None = None


def get_client() -> httpx.Client:
    """Return a shared synchronous `httpx.Client` instance."""
    global _sync_client
    if _sync_client is None or _sync_client.is_closed:
        _sync_client = httpx.Client(
            timeout=DEFAULT_TIMEOUT,
            headers=DEFAULT_HEADERS,
            follow_redirects=True,
        )
    return _sync_client


def create_async_client(**kwargs: Any) -> httpx.AsyncClient:
    """Create a configured asynchronous `httpx.AsyncClient`."""
    kwargs.setdefault("timeout", DEFAULT_TIMEOUT)
    kwargs.setdefault("headers", DEFAULT_HEADERS)
    kwargs.setdefault("follow_redirects", True)
    return httpx.AsyncClient(**kwargs)


def get(url: str, **kwargs: Any) -> httpx.Response:
    """Perform a synchronous HTTP GET request."""
    return get_client().get(url, **kwargs)


def post(url: str, **kwargs: Any) -> httpx.Response:
    """Perform a synchronous HTTP POST request."""
    return get_client().post(url, **kwargs)


async def aget(url: str, **kwargs: Any) -> httpx.Response:
    """Perform an asynchronous HTTP GET request."""
    async with create_async_client() as client:
        return await client.get(url, **kwargs)


async def apost(url: str, **kwargs: Any) -> httpx.Response:
    """Perform an asynchronous HTTP POST request."""
    async with create_async_client() as client:
        return await client.post(url, **kwargs)


def download_file(
    url: str,
    dest: str | Path,
    progress_callback: Callable[[int, int, int], None] | None = None,
    chunk_size: int = 8192,
) -> Path:
    """Stream-download a file via `httpx`, optionally reporting `(block_num, block_size, total_size)`."""
    dest_path = Path(dest)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    with get_client().stream("GET", url) as response:
        response.raise_for_status()
        total_size = int(response.headers.get("content-length", -1))
        block_num = 0
        with open(dest_path, "wb") as fh:
            for chunk in response.iter_bytes(chunk_size=chunk_size):
                fh.write(chunk)
                block_num += 1
                if progress_callback is not None:
                    progress_callback(block_num, chunk_size, total_size)
    return dest_path
