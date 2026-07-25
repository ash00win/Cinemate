import hashlib
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

# Enough to make a watchlist page feel instant on a cold cache without opening
# a connection per row against a third-party API.
MAX_PARALLEL_FETCHES = 8


class TMDBError(Exception):
    """
    Raised when TMDB cannot be reached or answers with an error.

    Deliberately a plain exception rather than a DRF one: the service layer
    should not know how the API represents failures. config.exception_handler
    is the single place that turns this into a response.
    """

    def __init__(self, message="The movie database is currently unavailable."):
        self.message = message

        super().__init__(message)


# TMDB's catalogue barely moves. Details for a released film are effectively
# immutable, while listings (trending, popular) turn over slowly enough that an
# hour of staleness is invisible to a user and removes almost all outbound
# traffic.
CACHE_TTL_DETAIL = 60 * 60 * 24
CACHE_TTL_LIST = 60 * 60
CACHE_TTL_SEARCH = 60 * 10


class TMDBClient:
    BASE_URL = "https://api.themoviedb.org/3"

    TIMEOUT_SECONDS = 10

    def __init__(self):
        self.headers = {
            "User-Agent": "Cinemate/1.0",
        }

    @property
    def api_key(self):
        # Read per call rather than at construction: the module-level client
        # instance is built at import time, before a test's override_settings
        # has had any chance to set the key.
        return settings.TMDB_API_KEY

    def _cache_key(self, endpoint, params):
        # api_key is deliberately excluded — it is a credential, not part of the
        # identity of the resource, and it would leak into a shared backend.
        fingerprint = repr(sorted((params or {}).items()))

        digest = hashlib.sha256(f"{endpoint}{fingerprint}".encode()).hexdigest()[:32]

        return f"tmdb:{digest}"

    def get(self, endpoint, params=None, cache_timeout=CACHE_TTL_LIST):
        """
        Fetch an endpoint, serving from cache when possible.

        Raises TMDBError on any transport or HTTP failure. This used to return
        ``{"error": True, "results": []}``, which reached the browser as a 200
        with an empty list — indistinguishable from "this film genuinely has no
        similar titles".
        """
        params = dict(params or {})

        cache_key = self._cache_key(endpoint, params)

        cached = cache.get(cache_key)

        if cached is not None:
            return cached

        params["api_key"] = self.api_key

        try:
            response = requests.get(
                f"{self.BASE_URL}{endpoint}",
                params=params,
                headers=self.headers,
                timeout=self.TIMEOUT_SECONDS,
            )

            response.raise_for_status()

            data = response.json()

        except requests.exceptions.Timeout as error:
            logger.warning("TMDB timeout for %s: %s", endpoint, error)

            raise TMDBError("The movie database took too long to respond.") from error

        except requests.exceptions.HTTPError as error:
            status = error.response.status_code if error.response is not None else None

            logger.warning("TMDB returned %s for %s", status, endpoint)

            if status == 404:
                raise TMDBError("That title could not be found.") from error

            raise TMDBError() from error

        except requests.exceptions.RequestException as error:
            logger.warning("TMDB request failed for %s: %s", endpoint, error)

            raise TMDBError() from error

        except ValueError as error:
            # requests raises this when the body is not valid JSON.
            logger.warning("TMDB returned a non-JSON body for %s", endpoint)

            raise TMDBError() from error

        if cache_timeout:
            cache.set(cache_key, data, cache_timeout)

        return data

    def get_detail(self, endpoint, params=None):
        """A single record, cached for a day rather than an hour."""
        return self.get(endpoint, params=params, cache_timeout=CACHE_TTL_DETAIL)

    def get_details_bulk(self, endpoints_by_key):
        """
        Fetch several detail endpoints at once, given ``{key: endpoint}``.

        TMDB has no bulk endpoint, so "at once" means two things: cache hits
        cost a single get_many with no I/O at all, and whatever is left runs
        concurrently instead of one blocking request after another. A watchlist
        of twenty films used to be twenty serial round trips inside one
        response.

        A key whose fetch fails is absent from the result rather than failing
        the whole page — one delisted film should not empty a watchlist.
        """
        cache_keys = {
            key: self._cache_key(endpoint, {})
            for key, endpoint in endpoints_by_key.items()
        }

        cached = cache.get_many(list(cache_keys.values()))

        results = {}

        misses = []

        for key, endpoint in endpoints_by_key.items():
            hit = cached.get(cache_keys[key])

            if hit is not None:
                results[key] = hit
            else:
                misses.append((key, endpoint))

        if not misses:
            return results

        with ThreadPoolExecutor(
            max_workers=min(MAX_PARALLEL_FETCHES, len(misses))
        ) as pool:
            futures = {
                pool.submit(self.get_detail, endpoint): key for key, endpoint in misses
            }

            for future in as_completed(futures):
                key = futures[future]

                try:
                    results[key] = future.result()
                except TMDBError:
                    logger.warning("Dropping %s from a bulk fetch", key)

        return results

    def search_movies(self, query):
        return self.get(
            "/search/movie",
            params={"query": query},
            cache_timeout=CACHE_TTL_SEARCH,
        )
