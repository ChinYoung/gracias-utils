import os

import pytest

from gracias_utils.service.uapi import fetch_bilibili_hotboard


@pytest.mark.integration
def test_get_hotboard_integration():
    """Calls the real /hotboard endpoint; requires network access."""
    base_url = os.getenv("UAPI_BASE_URL", "https://uapis.cn")
    data = fetch_bilibili_hotboard()
    assert data, f"Expected non-empty response from {base_url}/hotboard"
