import pytest
import responses
from django.urls import reverse

from apps.watchlist.models import Watchlist
from tests.conftest import TMDB_MOVIE
from tests.factories import WatchlistFactory

pytestmark = pytest.mark.django_db


def list_url():
    return reverse("watchlist-list-create")


def detail_url(tmdb_movie_id):
    return reverse("watchlist-delete", args=[tmdb_movie_id])


def stub_tmdb_movie(movie_id):
    """Watchlist rows hydrate themselves from TMDB; no test may hit the network."""
    responses.add(
        responses.GET,
        f"https://api.themoviedb.org/3/movie/{movie_id}",
        json={**TMDB_MOVIE, "id": movie_id},
    )


def test_list_requires_authentication(api_client):
    assert api_client.get(list_url()).status_code == 401


def test_create_requires_authentication(api_client):
    assert api_client.post(list_url(), {"tmdb_movie_id": 500}).status_code == 401


@responses.activate
def test_create_adds_a_movie_for_the_current_user(auth_client, user):
    stub_tmdb_movie(500)

    response = auth_client.post(list_url(), {"tmdb_movie_id": 500})

    assert response.status_code == 201
    assert Watchlist.objects.filter(user=user, tmdb_movie_id=500).exists()


@responses.activate
def test_create_embeds_the_movie_details(auth_client):
    stub_tmdb_movie(500)

    response = auth_client.post(list_url(), {"tmdb_movie_id": 500})

    assert response.data["movie"]["title"] == "Inception"
    assert response.data["movie"]["poster_url"].endswith("/poster.jpg")


@responses.activate
def test_create_rejects_a_duplicate(auth_client, user):
    stub_tmdb_movie(500)

    WatchlistFactory(user=user, tmdb_movie_id=500)

    response = auth_client.post(list_url(), {"tmdb_movie_id": 500})

    assert response.status_code == 400
    assert Watchlist.objects.filter(user=user, tmdb_movie_id=500).count() == 1


@responses.activate
def test_list_returns_only_the_callers_own_rows(auth_client, user, other_user):
    stub_tmdb_movie(111)
    stub_tmdb_movie(222)

    WatchlistFactory(user=user, tmdb_movie_id=111)
    WatchlistFactory(user=other_user, tmdb_movie_id=222)

    response = auth_client.get(list_url())

    assert response.status_code == 200
    assert [row["tmdb_movie_id"] for row in response.data] == [111]


def test_delete_removes_the_row(auth_client, user):
    WatchlistFactory(user=user, tmdb_movie_id=333)

    response = auth_client.delete(detail_url(333))

    assert response.status_code == 200
    assert not Watchlist.objects.filter(tmdb_movie_id=333).exists()


def test_delete_returns_404_for_a_movie_not_on_the_list(auth_client):
    assert auth_client.delete(detail_url(999)).status_code == 404


def test_delete_cannot_touch_another_users_row(auth_client, other_user):
    WatchlistFactory(user=other_user, tmdb_movie_id=444)

    response = auth_client.delete(detail_url(444))

    assert response.status_code == 404
    assert Watchlist.objects.filter(user=other_user, tmdb_movie_id=444).exists()
