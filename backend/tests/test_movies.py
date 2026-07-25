from datetime import datetime

import responses
from django.urls import reverse

from apps.movies.utils.movie_transformer import (
    PLACEHOLDER_IMAGE,
    transform_movie,
    transform_movie_list,
)
from tests.conftest import TMDB_MOVIE

TMDB = "https://api.themoviedb.org/3"


# --- transformers (pure, no database, no network) ---------------------------


def test_transform_movie_maps_the_fields_the_frontend_reads():
    result = transform_movie(TMDB_MOVIE)

    assert result["id"] == 27205
    assert result["title"] == "Inception"
    assert result["rating"] == 8.4
    assert result["runtime"] == 148
    assert result["poster_url"] == "https://image.tmdb.org/t/p/w500/poster.jpg"
    assert result["backdrop_url"] == "https://image.tmdb.org/t/p/original/backdrop.jpg"


def test_transform_movie_falls_back_to_a_placeholder_image():
    result = transform_movie({**TMDB_MOVIE, "poster_path": None})

    assert result["poster_url"] == PLACEHOLDER_IMAGE


def test_transform_movie_tolerates_a_sparse_payload():
    result = transform_movie({"id": 1})

    assert result["rating"] == 0
    assert result["vote_count"] == 0
    assert result["adult"] is False
    assert result["title"] is None


def test_transform_movie_list_preserves_pagination():
    result = transform_movie_list(
        {"page": 2, "total_pages": 9, "total_results": 3, "results": [TMDB_MOVIE]}
    )

    assert result["page"] == 2
    assert result["total_pages"] == 9
    assert len(result["results"]) == 1
    assert result["results"][0]["title"] == "Inception"


def test_transform_movie_list_handles_a_missing_results_key():
    assert transform_movie_list({})["results"] == []


# --- endpoints --------------------------------------------------------------


@responses.activate
def test_trending_returns_transformed_movies(api_client, tmdb_list):
    responses.add(responses.GET, f"{TMDB}/trending/movie/week", json=tmdb_list)

    response = api_client.get(reverse("trending-movies"))

    assert response.status_code == 200
    assert response.data["results"][0]["poster_url"].startswith(
        "https://image.tmdb.org"
    )


@responses.activate
def test_trending_forwards_the_page_parameter(api_client, tmdb_list):
    responses.add(responses.GET, f"{TMDB}/trending/movie/week", json=tmdb_list)

    api_client.get(reverse("trending-movies"), {"page": 3})

    assert "page=3" in responses.calls[0].request.url


@responses.activate
def test_search_requires_a_query(api_client):
    response = api_client.get(reverse("search-movies"))

    assert response.status_code == 400


@responses.activate
def test_search_passes_the_raw_query_through(api_client, tmdb_list):
    responses.add(responses.GET, f"{TMDB}/search/movie", json=tmdb_list)

    response = api_client.get(reverse("search-movies"), {"q": "Fast & Furious"})

    assert response.status_code == 200
    # The ampersand must survive as part of the query, not split it in two.
    assert "Fast+%26+Furious" in responses.calls[0].request.url


@responses.activate
def test_upcoming_drops_movies_older_than_last_year(api_client):
    current_year = datetime.now().year

    responses.add(
        responses.GET,
        f"{TMDB}/movie/upcoming",
        json={
            "page": 1,
            "total_pages": 1,
            "total_results": 3,
            "results": [
                {**TMDB_MOVIE, "id": 1, "release_date": f"{current_year + 1}-01-01"},
                {**TMDB_MOVIE, "id": 2, "release_date": "1998-01-01"},
                {**TMDB_MOVIE, "id": 3, "release_date": None},
            ],
        },
    )

    response = api_client.get(reverse("upcoming-movies"))

    assert [movie["id"] for movie in response.data["results"]] == [1]


@responses.activate
def test_movie_details_returns_a_single_transformed_movie(api_client, tmdb_movie):
    responses.add(responses.GET, f"{TMDB}/movie/27205", json=tmdb_movie)

    response = api_client.get(reverse("movie-details", args=[27205]))

    assert response.status_code == 200
    assert response.data["title"] == "Inception"


@responses.activate
def test_movies_by_genre_filters_on_the_genre_id(api_client, tmdb_list):
    responses.add(responses.GET, f"{TMDB}/discover/movie", json=tmdb_list)

    response = api_client.get(reverse("movies-by-genre", args=[28]))

    assert response.status_code == 200
    assert "with_genres=28" in responses.calls[0].request.url


@responses.activate
def test_credits_are_capped_at_fifteen_cast_members(api_client):
    responses.add(
        responses.GET,
        f"{TMDB}/movie/27205/credits",
        json={
            "cast": [
                {
                    "id": index,
                    "name": f"Actor {index}",
                    "character": f"Role {index}",
                    "profile_path": "/face.jpg",
                }
                for index in range(30)
            ]
        },
    )

    response = api_client.get(reverse("movie-credits", args=[27205]))

    assert response.status_code == 200
    assert len(response.data) == 15
    assert response.data[0]["profile_url"].endswith("/face.jpg")


@responses.activate
def test_credits_leave_profile_url_null_when_there_is_no_photo(api_client):
    responses.add(
        responses.GET,
        f"{TMDB}/movie/27205/credits",
        json={
            "cast": [
                {"id": 1, "name": "Ada", "character": "Self", "profile_path": None}
            ]
        },
    )

    response = api_client.get(reverse("movie-credits", args=[27205]))

    assert response.data[0]["profile_url"] is None


@responses.activate
def test_actor_details_returns_the_biography(api_client):
    responses.add(
        responses.GET,
        f"{TMDB}/person/525",
        json={
            "id": 525,
            "name": "Christopher Nolan",
            "biography": "A director.",
            "birthday": "1970-07-30",
            "place_of_birth": "London",
            "popularity": 12.3,
            "profile_path": "/nolan.jpg",
        },
    )

    response = api_client.get(reverse("actor-details", args=[525]))

    assert response.status_code == 200
    assert response.data["name"] == "Christopher Nolan"
    assert response.data["profile_url"].endswith("/nolan.jpg")


@responses.activate
def test_actor_movies_are_capped_at_twenty(api_client):
    responses.add(
        responses.GET,
        f"{TMDB}/person/525/movie_credits",
        json={
            "cast": [
                {
                    "id": index,
                    "title": f"Movie {index}",
                    "poster_path": "/p.jpg",
                    "vote_average": 7.0,
                    "release_date": "2010-01-01",
                }
                for index in range(40)
            ]
        },
    )

    response = api_client.get(reverse("actor-movies", args=[525]))

    assert len(response.data) == 20
