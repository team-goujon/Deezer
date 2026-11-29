import os

import pytest
import requests


BASE_URL = os.environ.get("E2E_BASE_URL", "http://127.0.0.1:5000")
TIMEOUT = 10

EXPIRED_COOKIES_MESSAGE = (
    "Deezer rejected DEEZER_ARL / DEEZER_SID. The cookies have probably "
    "expired: refresh the TEST_DEEZER_ARL and TEST_DEEZER_SID secrets "
    "(or your local .env). Do not adapt the assertions to the login page."
)


def login(session: requests.Session, base_url: str, cookies: dict) -> requests.Response:
    """Se connecte via le formulaire web et échoue explicitement si Deezer rejette les cookies."""
    response = session.post(
        f"{base_url}/login",
        data=cookies,
        allow_redirects=True,
        timeout=TIMEOUT,
    )
    if response.url == f"{base_url}/login" and "Invalid cookies" in response.text:
        pytest.fail(EXPIRED_COOKIES_MESSAGE)
    return response
