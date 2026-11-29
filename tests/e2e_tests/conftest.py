import time
import uuid

import pytest
import requests
from flask import g

from tests.e2e_tests.helpers import BASE_URL, login


@pytest.fixture(scope="session")
def live_app():
    """Attend que l'application déjà lancée réponde avant de la tester."""
    deadline = time.monotonic() + 30
    last_error = None
    while time.monotonic() < deadline:
        try:
            response = requests.get(f"{BASE_URL}/login", timeout=1)
            if response.status_code == 200:
                break
        except requests.RequestException as error:
            last_error = error
            time.sleep(1)
    else:
        pytest.fail(
            f"Application is not available at {BASE_URL}. "
            f"Start it before running e2e tests. Last error: {last_error}"
        )

    yield BASE_URL


@pytest.fixture
def logged_in_session(live_app, deezer_cookies):
    """Session requests déjà authentifiée sur l'application lancée."""
    session = requests.Session()
    response = login(session, live_app, deezer_cookies)
    assert response.url == f"{live_app}/", f"Login did not land on the menu: {response.url}"
    yield session
    session.close()


@pytest.fixture
def temp_playlist_name(flask_app, full_auth):
    """Nom de playlist unique ; toute playlist portant ce nom est supprimée de Deezer après le test.

    À utiliser pour les tests qui enregistrent une playlist sur le vrai compte de test.
    """
    from service import DeezerService

    name = f"e2e-{uuid.uuid4().hex[:8]}"
    yield name

    with flask_app.app_context():
        g.auth = full_auth
        service = DeezerService()
        for playlist in service.get_all_playlists(str(full_auth["user_id"])):
            if playlist["name"] == name:
                service.api.delete_playlist(playlist["id"])
