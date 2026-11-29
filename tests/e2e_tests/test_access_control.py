import pytest
import requests

from tests.e2e_tests.helpers import TIMEOUT


PROTECTED_ROUTES = [
    "/",
    "/playlist_parameters",
    "/save_playlist",
    "/artist_selection",
    "/playlists_to_edit",
    "/edit_playlist",
]


@pytest.mark.parametrize("route", PROTECTED_ROUTES)
@pytest.mark.parametrize("method", ["GET", "POST"])
def test_protected_route_redirects_anonymous_user_to_login(live_app, route, method):
    response = requests.request(
        method,
        f"{live_app}{route}",
        allow_redirects=False,
        timeout=TIMEOUT,
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
