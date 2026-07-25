import pytest
import responses
from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse

from apps.movies.services.movie_service import get_movie_summaries
from apps.movies.services.tmdb_client import TMDBClient, TMDBError
from tests.conftest import TMDB_MOVIE

TMDB = "https://api.themoviedb.org/3"


@responses.activate
def test_a_repeated_call_is_served_from_cache():
    responses.add(responses.GET, f"{TMDB}/movie/27205", json=TMDB_MOVIE)

    client = TMDBClient()

    client.get_detail("/movie/27205")
    client.get_detail("/movie/27205")
    client.get_detail("/movie/27205")

    assert len(responses.calls) == 1


@responses.activate
def test_different_params_are_cached_separately():
    responses.add(responses.GET, f"{TMDB}/movie/popular", json={"results": []})

    client = TMDBClient()

    client.get("/movie/popular", params={"page": 1})
    client.get("/movie/popular", params={"page": 2})

    assert len(responses.calls) == 2


@responses.activate
def test_the_api_key_is_kept_out_of_the_cache_key():
    client = TMDBClient()

    with override_settings(TMDB_API_KEY="key-one"):
        first = client._cache_key("/movie/1", {"page": 1})

    with override_settings(TMDB_API_KEY="key-two"):
        second = client._cache_key("/movie/1", {"page": 1})

    assert first == second


@responses.activate
def test_a_transport_failure_raises_rather_than_faking_an_empty_result():
    responses.add(
        responses.GET,
        f"{TMDB}/movie/popular",
        body=responses.ConnectionError("boom"),
    )

    with pytest.raises(TMDBError):
        TMDBClient().get("/movie/popular")


@responses.activate
def test_a_500_from_tmdb_raises():
    responses.add(responses.GET, f"{TMDB}/movie/popular", status=500)

    with pytest.raises(TMDBError):
        TMDBClient().get("/movie/popular")


@responses.activate
def test_a_404_says_so_specifically():
    responses.add(responses.GET, f"{TMDB}/movie/999", status=404)

    with pytest.raises(TMDBError, match="could not be found"):
        TMDBClient().get_detail("/movie/999")


@responses.activate
def test_a_failure_is_not_cached():
    responses.add(responses.GET, f"{TMDB}/movie/27205", status=500)
    responses.add(responses.GET, f"{TMDB}/movie/27205", json=TMDB_MOVIE)

    client = TMDBClient()

    with pytest.raises(TMDBError):
        client.get_detail("/movie/27205")

    # The retry must reach TMDB, not be served a cached error.
    assert client.get_detail("/movie/27205")["title"] == "Inception"


@responses.activate
def test_a_malformed_body_raises_instead_of_propagating_a_json_error():
    responses.add(
        responses.GET,
        f"{TMDB}/movie/popular",
        body="<html>maintenance</html>",
        content_type="text/html",
    )

    with pytest.raises(TMDBError):
        TMDBClient().get("/movie/popular")


# --- bulk fetching ----------------------------------------------------------


@responses.activate
def test_bulk_fetch_returns_every_requested_movie():
    for movie_id in (1, 2, 3):
        responses.add(
            responses.GET,
            f"{TMDB}/movie/{movie_id}",
            json={**TMDB_MOVIE, "id": movie_id, "title": f"Movie {movie_id}"},
        )

    summaries = get_movie_summaries([1, 2, 3])

    assert set(summaries) == {1, 2, 3}
    assert summaries[2]["title"] == "Movie 2"


@responses.activate
def test_bulk_fetch_hits_tmdb_once_per_distinct_id():
    responses.add(responses.GET, f"{TMDB}/movie/7", json={**TMDB_MOVIE, "id": 7})

    get_movie_summaries([7, 7, 7, 7])

    assert len(responses.calls) == 1


@responses.activate
def test_bulk_fetch_uses_the_cache_warmed_by_an_earlier_single_call():
    responses.add(responses.GET, f"{TMDB}/movie/7", json={**TMDB_MOVIE, "id": 7})

    TMDBClient().get_detail("/movie/7")

    get_movie_summaries([7])

    assert len(responses.calls) == 1


@responses.activate
def test_one_dead_movie_does_not_empty_the_whole_batch():
    responses.add(responses.GET, f"{TMDB}/movie/1", json={**TMDB_MOVIE, "id": 1})
    responses.add(responses.GET, f"{TMDB}/movie/2", status=404)

    summaries = get_movie_summaries([1, 2])

    assert summaries[1]["title"] == "Inception"
    assert summaries[2]["title"] == "Title unavailable"


def test_an_empty_id_list_makes_no_request():
    assert get_movie_summaries([]) == {}


# --- how failures reach the client ------------------------------------------


@responses.activate
def test_an_upstream_outage_is_reported_as_502_not_500(api_client):
    responses.add(
        responses.GET,
        f"{TMDB}/trending/movie/week",
        body=responses.ConnectionError("boom"),
    )

    response = api_client.get(reverse("trending-movies"))

    assert response.status_code == 502
    assert "unavailable" in response.data["error"]


@responses.activate
def test_the_error_body_does_not_leak_internal_exception_text(api_client):
    responses.add(
        responses.GET,
        f"{TMDB}/trending/movie/week",
        body=responses.ConnectionError("psycopg2 secret internals"),
    )

    response = api_client.get(reverse("trending-movies"))

    assert "psycopg2" not in str(response.data)


@responses.activate
def test_a_cached_listing_survives_tmdb_going_down(api_client, tmdb_list):
    responses.add(responses.GET, f"{TMDB}/trending/movie/week", json=tmdb_list)

    assert api_client.get(reverse("trending-movies")).status_code == 200

    responses.reset()
    responses.add(
        responses.GET,
        f"{TMDB}/trending/movie/week",
        body=responses.ConnectionError("boom"),
    )

    # Still 200: the cache is what stands between an upstream outage and a
    # broken homepage.
    assert api_client.get(reverse("trending-movies")).status_code == 200


def test_the_cache_fixture_really_clears_between_tests():
    assert cache.get("tmdb:anything") is None
