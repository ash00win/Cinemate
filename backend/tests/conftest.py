import pytest
from django.core.cache import cache
from rest_framework.test import APIClient

from tests.factories import UserFactory

# A TMDB movie payload trimmed to the fields the transformer actually reads.
TMDB_MOVIE = {
    "id": 27205,
    "title": "Inception",
    "overview": "A thief who steals corporate secrets.",
    "poster_path": "/poster.jpg",
    "backdrop_path": "/backdrop.jpg",
    "release_date": "2010-07-15",
    "vote_average": 8.4,
    "vote_count": 36081,
    "popularity": 123.4,
    "runtime": 148,
    "original_language": "en",
    "status": "Released",
    "adult": False,
}

TMDB_LIST = {
    "page": 1,
    "total_pages": 5,
    "total_results": 100,
    "results": [TMDB_MOVIE],
}


@pytest.fixture(autouse=True)
def clear_cache():
    """
    TMDB responses are cached, so without this a mocked payload from one test
    would be served to the next one — and the test that mocks a *failure* would
    quietly pass on the previous test's cached success.
    """
    cache.clear()

    yield

    cache.clear()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def other_user(db):
    return UserFactory()


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)

    return api_client


@pytest.fixture
def tmdb_movie():
    return dict(TMDB_MOVIE)


@pytest.fixture
def tmdb_list():
    return {**TMDB_LIST, "results": [dict(TMDB_MOVIE)]}
