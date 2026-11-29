import requests

from tests.e2e_tests.helpers import TIMEOUT, login


def test_unauthenticated_user_can_reach_login_page(live_app):
    session = requests.Session()

    response = session.get(f"{live_app}/", allow_redirects=False, timeout=TIMEOUT)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

    response = session.get(f"{live_app}/login", timeout=TIMEOUT)

    assert response.status_code == 200
    assert "<title>Login - Deezer Service by Goujon</title>" in response.text


def test_login_form_rejects_missing_cookies(live_app):
    response = requests.post(
        f"{live_app}/login",
        data={"arl": "", "sid": ""},
        timeout=TIMEOUT,
    )

    assert response.status_code == 200
    assert "Both arl and sid cookies are required" in response.text


def test_login_form_rejects_invalid_cookies(live_app):
    response = requests.post(
        f"{live_app}/login",
        data={"arl": "invalid-arl", "sid": "invalid-sid"},
        allow_redirects=True,
        timeout=TIMEOUT,
    )

    assert response.status_code == 200
    assert response.url == f"{live_app}/login"
    assert "Invalid cookies" in response.text


def test_user_can_login_with_deezer_cookies(live_app, deezer_cookies):
    session = requests.Session()

    response = login(session, live_app, deezer_cookies)

    assert response.status_code == 200
    assert response.url == f"{live_app}/"
    assert "New playlist" in response.text
    assert "Edit existing playlist" in response.text


def test_authenticated_user_is_redirected_from_login_to_menu(live_app, logged_in_session):
    response = logged_in_session.get(f"{live_app}/login", allow_redirects=False, timeout=TIMEOUT)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_session_persists_across_requests(live_app, logged_in_session):
    for _ in range(2):
        response = logged_in_session.get(f"{live_app}/", allow_redirects=False, timeout=TIMEOUT)

        assert response.status_code == 200
        assert "New playlist" in response.text


def test_logout_clears_session(live_app, logged_in_session):
    response = logged_in_session.get(f"{live_app}/logout", allow_redirects=False, timeout=TIMEOUT)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

    response = logged_in_session.get(f"{live_app}/", allow_redirects=False, timeout=TIMEOUT)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
