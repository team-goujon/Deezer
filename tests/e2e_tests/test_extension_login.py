import pytest
import requests

from tests.e2e_tests.helpers import EXPIRED_COOKIES_MESSAGE, TIMEOUT


EXTENSION_ORIGINS = ["moz-extension://e2e-test", "chrome-extension://e2e-test"]


def post_extension_login(base_url, payload, session=None, origin=None):
    headers = {"Origin": origin} if origin else {}
    return (session or requests).post(
        f"{base_url}/login-via-extension",
        json=payload,
        headers=headers,
        timeout=TIMEOUT,
    )


def test_extension_login_with_valid_cookies_opens_menu(live_app, deezer_cookies):
    session = requests.Session()

    response = post_extension_login(live_app, deezer_cookies, session=session)

    if response.status_code == 401:
        pytest.fail(EXPIRED_COOKIES_MESSAGE)
    assert response.status_code == 200
    assert response.json() == {"ok": True}

    response = session.get(f"{live_app}/", allow_redirects=False, timeout=TIMEOUT)

    assert response.status_code == 200
    assert "New playlist" in response.text


def test_extension_login_rejects_missing_cookies(live_app):
    response = post_extension_login(live_app, {"arl": "", "sid": ""})

    assert response.status_code == 400
    assert response.json() == {"ok": False, "error": "missing cookies"}


def test_extension_login_rejects_invalid_cookies(live_app):
    response = post_extension_login(live_app, {"arl": "invalid-arl", "sid": "invalid-sid"})

    assert response.status_code == 401
    assert response.json() == {"ok": False, "error": "invalid cookies"}


@pytest.mark.parametrize("origin", EXTENSION_ORIGINS)
def test_extension_preflight_allows_extension_origin(live_app, origin):
    response = requests.options(
        f"{live_app}/login-via-extension",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type",
        },
        timeout=TIMEOUT,
    )

    assert response.status_code == 200
    assert response.headers["Access-Control-Allow-Origin"] == origin
    assert response.headers["Access-Control-Allow-Credentials"] == "true"
    assert "POST" in response.headers["Access-Control-Allow-Methods"]
    assert "Content-Type" in response.headers["Access-Control-Allow-Headers"]


@pytest.mark.parametrize("origin", EXTENSION_ORIGINS)
def test_extension_login_response_has_cors_headers(live_app, origin):
    response = post_extension_login(live_app, {"arl": "", "sid": ""}, origin=origin)

    assert response.headers["Access-Control-Allow-Origin"] == origin
    assert response.headers["Access-Control-Allow-Credentials"] == "true"


def test_extension_login_ignores_non_extension_origin(live_app):
    response = post_extension_login(live_app, {"arl": "", "sid": ""}, origin="https://evil.example")

    assert "Access-Control-Allow-Origin" not in response.headers
