"""Tests for httpx HTTP utilities and English/Chinese i18n support."""

from __future__ import annotations

import asyncio

import httpx

from sc2_coop_overlay.core import http as HTTP
from sc2_coop_overlay.core import i18n


def test_httpx_sync_and_async_clients():
    sync_client = HTTP.get_client()
    assert isinstance(sync_client, httpx.Client)
    assert sync_client.follow_redirects is True

    async def _check_async():
        async with HTTP.create_async_client() as client:
            assert isinstance(client, httpx.AsyncClient)
            assert client.follow_redirects is True

    asyncio.run(_check_async())


def test_i18n_translations_and_fallback():
    assert i18n.translate_text("Settings", "zh_CN") == "设置"
    assert i18n.translate_text("Dark theme", "zh_CN") == "深色主题"
    assert i18n.translate_text("Settings", "en") == "Settings"
    assert i18n.translate_text("The app is up to date (v2.48)", "zh_CN") == "当前已是最新版本 (v2.48)"
    assert i18n.resolve_language("invalid_lang") == "en"
