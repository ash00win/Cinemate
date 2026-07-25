from datetime import datetime

from ..utils.image_helper import build_image_url
from ..utils.movie_transformer import (
    PLACEHOLDER_IMAGE,
    transform_movie,
    transform_movie_list,
)
from .tmdb_client import TMDBClient

client = TMDBClient()


def get_trending_movies(page=1):
    data = client.get("/trending/movie/week", params={"page": page})

    return transform_movie_list(data)


def get_popular_movies(page=1):
    data = client.get("/movie/popular", params={"page": page})

    return transform_movie_list(data)


def get_top_rated_movies():
    data = client.get("/movie/top_rated")

    return transform_movie_list(data)


def get_upcoming_movies():
    data = client.get("/movie/upcoming")

    transformed_data = transform_movie_list(data)

    current_year = datetime.now().year

    filtered_results = []

    for movie in transformed_data["results"]:
        release_date = movie.get("release_date")

        if not release_date:
            continue

        try:
            movie_year = int(release_date[:4])
        except (TypeError, ValueError):
            # TMDB occasionally returns a malformed date; skip that row rather
            # than fail the whole listing.
            continue

        # remove ancient movies only
        if movie_year >= current_year - 1:
            filtered_results.append(movie)

    transformed_data["results"] = filtered_results

    return transformed_data


def get_movies_by_genre(genre_id, page=1):
    data = client.get(
        "/discover/movie",
        params={
            "with_genres": genre_id,
            "page": page,
        },
    )

    return transform_movie_list(data)


def search_movies(query):
    data = client.search_movies(query)

    return transform_movie_list(data)


def get_movie_details(movie_id):
    return transform_movie(client.get_detail(f"/movie/{movie_id}"))


def get_similar_movies(movie_id):
    data = client.get(f"/movie/{movie_id}/similar")

    return transform_movie_list(data)


def get_movie_videos(movie_id):
    return client.get(f"/movie/{movie_id}/videos")


def get_movie_reviews(movie_id):
    return client.get(f"/movie/{movie_id}/reviews")


def get_movie_summary(movie_id):
    """
    The compact shape embedded in a watchlist or comparison row.

    Same upstream call as get_movie_details, so the two share a cache entry.
    """
    return transform_movie(client.get_detail(f"/movie/{movie_id}"))


# Shown in place of a film TMDB will no longer serve. Returning None instead
# would put a null where every card in the UI expects an object.
UNAVAILABLE_MOVIE = {
    "id": None,
    "title": "Title unavailable",
    "overview": "",
    "poster_url": PLACEHOLDER_IMAGE,
    "backdrop_url": PLACEHOLDER_IMAGE,
    "release_date": None,
    "rating": 0,
    "vote_count": 0,
    "popularity": 0,
    "runtime": None,
    "original_language": None,
    "status": None,
    "adult": False,
}


def get_movie_summaries(movie_ids):
    """
    Summaries for many films, keyed by TMDB id.

    One call for a whole page of watchlist rows instead of one per row.
    """
    unique_ids = list(dict.fromkeys(movie_ids))

    if not unique_ids:
        return {}

    raw = client.get_details_bulk(
        {movie_id: f"/movie/{movie_id}" for movie_id in unique_ids}
    )

    return {
        movie_id: (
            transform_movie(raw[movie_id])
            if movie_id in raw
            else {**UNAVAILABLE_MOVIE, "id": movie_id}
        )
        for movie_id in unique_ids
    }


def get_movie_credits(movie_id):
    data = client.get_detail(f"/movie/{movie_id}/credits")

    return [
        {
            "id": actor["id"],
            "name": actor["name"],
            "character": actor.get("character"),
            "profile_url": build_image_url(actor.get("profile_path")),
        }
        for actor in data.get("cast", [])[:15]
    ]


def get_actor_details(actor_id):
    data = client.get_detail(f"/person/{actor_id}")

    return {
        "id": data.get("id"),
        "name": data.get("name"),
        "biography": data.get("biography"),
        "birthday": data.get("birthday"),
        "place_of_birth": data.get("place_of_birth"),
        "popularity": data.get("popularity"),
        "profile_url": build_image_url(data.get("profile_path")),
    }


def get_actor_movies(actor_id):
    data = client.get_detail(f"/person/{actor_id}/movie_credits")

    return [
        {
            "id": movie.get("id"),
            "title": movie.get("title"),
            "poster_url": build_image_url(movie.get("poster_path")),
            "rating": movie.get("vote_average", 0),
            "release_date": movie.get("release_date"),
        }
        for movie in data.get("cast", [])[:20]
    ]
