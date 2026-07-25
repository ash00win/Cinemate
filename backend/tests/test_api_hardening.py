"""Cross-cutting guarantees: default permissions and throttling."""

import pytest
import responses
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

from tests.conftest import TMDB_LIST

TMDB = "https://api.themoviedb.org/3"

pytestmark = pytest.mark.django_db


PROTECTED_URLS = [
    "/api/v1/watchlist/",
    "/api/v1/comparisons/",
    "/api/v1/auth/profile/",
]


@pytest.mark.parametrize("url", PROTECTED_URLS)
def test_private_endpoints_reject_anonymous_callers(api_client, url):
    assert api_client.get(url).status_code == 401


PUBLIC_URL_NAMES = [
    "trending-movies",
    "popular-movies",
    "top-rated-movies",
    "upcoming-movies",
]


@responses.activate
@pytest.mark.parametrize("url_name", PUBLIC_URL_NAMES)
def test_catalogue_endpoints_stay_public(api_client, url_name):
    responses.add(responses.GET, f"{TMDB}/trending/movie/week", json=TMDB_LIST)
    responses.add(responses.GET, f"{TMDB}/movie/popular", json=TMDB_LIST)
    responses.add(responses.GET, f"{TMDB}/movie/top_rated", json=TMDB_LIST)
    responses.add(responses.GET, f"{TMDB}/movie/upcoming", json=TMDB_LIST)

    assert api_client.get(reverse(url_name)).status_code == 200


def test_register_and_login_stay_reachable_while_signed_out(api_client):
    """
    DEFAULT_PERMISSION_CLASSES is IsAuthenticated, so the one thing that must
    not regress is the ability to create the account in the first place.
    """
    response = api_client.post(
        reverse("register"),
        {"username": "ada", "email": "ada@example.com", "password": "Testpass1!"},
    )

    assert response.status_code == 201

    assert (
        api_client.post(
            reverse("login"), {"username": "ada", "password": "x"}
        ).status_code
        == 400  # rejected on credentials, not on permissions
    )


@pytest.fixture
def tight_throttle(monkeypatch):
    """
    SimpleRateThrottle binds THROTTLE_RATES as a class attribute at import
    time, so override_settings cannot reach it — the rate has to be patched on
    the classes themselves.
    """
    rates = {"anon": "3/min", "user": "3/min"}

    for throttle_class in (AnonRateThrottle, UserRateThrottle):
        monkeypatch.setattr(throttle_class, "THROTTLE_RATES", rates)


@responses.activate
def test_an_anonymous_flood_is_throttled(tight_throttle):
    responses.add(responses.GET, f"{TMDB}/trending/movie/week", json=TMDB_LIST)

    client = APIClient()

    statuses = [client.get(reverse("trending-movies")).status_code for _ in range(5)]

    assert statuses[:3] == [200, 200, 200]
    assert statuses[3:] == [429, 429]


@responses.activate
def test_a_signed_in_user_gets_their_own_budget(tight_throttle, user):
    responses.add(responses.GET, f"{TMDB}/trending/movie/week", json=TMDB_LIST)

    anon = APIClient()

    for _ in range(4):
        anon.get(reverse("trending-movies"))

    signed_in = APIClient()
    signed_in.force_authenticate(user=user)

    # The anonymous flood above must not have spent this user's allowance.
    assert signed_in.get(reverse("trending-movies")).status_code == 200
