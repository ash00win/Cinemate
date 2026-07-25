import pytest
import responses
from django.urls import reverse

from apps.comparisons.models import Comparison, ComparisonMovie
from tests.conftest import TMDB_MOVIE
from tests.factories import ComparisonFactory, ComparisonMovieFactory

pytestmark = pytest.mark.django_db

TMDB = "https://api.themoviedb.org/3"


def stub_tmdb_movie(movie_id):
    responses.add(
        responses.GET,
        f"{TMDB}/movie/{movie_id}",
        json={**TMDB_MOVIE, "id": movie_id},
    )


def test_list_requires_authentication(api_client):
    assert api_client.get(reverse("comparison-list-create")).status_code == 401


def test_create_saves_a_comparison_for_the_caller(auth_client, user):
    response = auth_client.post(
        reverse("comparison-list-create"), {"title": "Nolan Showdown"}
    )

    assert response.status_code == 201
    assert Comparison.objects.get(user=user).title == "Nolan Showdown"


@responses.activate
def test_list_returns_only_the_callers_comparisons(auth_client, user, other_user):
    ComparisonFactory(user=user, title="Mine")
    ComparisonFactory(user=other_user, title="Theirs")

    response = auth_client.get(reverse("comparison-list-create"))

    assert [row["title"] for row in response.data] == ["Mine"]


@responses.activate
def test_add_movie_attaches_it_and_returns_the_comparison(auth_client, user):
    stub_tmdb_movie(27205)

    comparison = ComparisonFactory(user=user)

    response = auth_client.post(
        reverse("comparison-add-movie", args=[comparison.id]),
        {"tmdb_movie_id": 27205},
    )

    assert response.status_code == 201
    assert response.data["movies"][0]["movie"]["title"] == "Inception"
    assert ComparisonMovie.objects.filter(comparison=comparison).count() == 1


@responses.activate
def test_add_movie_rejects_a_duplicate(auth_client, user):
    stub_tmdb_movie(27205)

    comparison = ComparisonFactory(user=user)
    ComparisonMovieFactory(comparison=comparison, tmdb_movie_id=27205)

    response = auth_client.post(
        reverse("comparison-add-movie", args=[comparison.id]),
        {"tmdb_movie_id": 27205},
    )

    assert response.status_code == 400
    assert ComparisonMovie.objects.filter(comparison=comparison).count() == 1


def test_add_movie_requires_a_movie_id(auth_client, user):
    comparison = ComparisonFactory(user=user)

    response = auth_client.post(
        reverse("comparison-add-movie", args=[comparison.id]), {}
    )

    assert response.status_code == 400


def test_add_movie_cannot_target_another_users_comparison(auth_client, other_user):
    comparison = ComparisonFactory(user=other_user)

    response = auth_client.post(
        reverse("comparison-add-movie", args=[comparison.id]),
        {"tmdb_movie_id": 27205},
    )

    assert response.status_code == 404
    assert not ComparisonMovie.objects.exists()


def test_remove_movie_detaches_it(auth_client, user):
    comparison = ComparisonFactory(user=user)
    ComparisonMovieFactory(comparison=comparison, tmdb_movie_id=27205)

    response = auth_client.delete(
        reverse("comparison-remove-movie", args=[comparison.id, 27205])
    )

    assert response.status_code == 204
    assert not ComparisonMovie.objects.exists()


def test_remove_movie_returns_404_when_not_attached(auth_client, user):
    comparison = ComparisonFactory(user=user)

    response = auth_client.delete(
        reverse("comparison-remove-movie", args=[comparison.id, 999])
    )

    assert response.status_code == 404


def test_delete_removes_the_comparison_and_its_movies(auth_client, user):
    comparison = ComparisonFactory(user=user)
    ComparisonMovieFactory(comparison=comparison)

    response = auth_client.delete(reverse("comparison-delete", args=[comparison.id]))

    assert response.status_code == 204
    assert not Comparison.objects.exists()
    assert not ComparisonMovie.objects.exists()


def test_delete_cannot_touch_another_users_comparison(auth_client, other_user):
    comparison = ComparisonFactory(user=other_user)

    response = auth_client.delete(reverse("comparison-delete", args=[comparison.id]))

    assert response.status_code == 404
    assert Comparison.objects.filter(id=comparison.id).exists()
