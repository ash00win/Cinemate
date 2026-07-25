"""
Read-only proxies over TMDB.

Every view here used to carry its own try/except returning
``{"error": str(error)}`` with a 500. That is handled once now, in
config.exception_handler, so a view's whole job is to name the service function
and pull its parameters off the request.
"""

from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from rest_framework.views import APIView

from .services import movie_service


class TMDBProxyView(APIView):
    """
    Base for the catalogue endpoints: public, but throttled.

    Public because browsing does not require an account. Throttled because each
    request can cost an upstream call billed against our TMDB key.
    """

    permission_classes = [AllowAny]

    throttle_classes = [AnonRateThrottle, UserRateThrottle]


class TrendingMoviesView(TMDBProxyView):
    def get(self, request):
        page = request.query_params.get("page", 1)

        return Response(movie_service.get_trending_movies(page))


class PopularMoviesView(TMDBProxyView):
    def get(self, request):
        page = request.query_params.get("page", 1)

        return Response(movie_service.get_popular_movies(page))


class TopRatedMoviesView(TMDBProxyView):
    def get(self, request):
        return Response(movie_service.get_top_rated_movies())


class UpcomingMoviesView(TMDBProxyView):
    def get(self, request):
        return Response(movie_service.get_upcoming_movies())


class SearchMoviesView(TMDBProxyView):
    def get(self, request):
        query = request.query_params.get("q", "").strip()

        if not query:
            return Response({"error": "Search query required"}, status=400)

        return Response(movie_service.search_movies(query))


class MoviesByGenreView(TMDBProxyView):
    def get(self, request, genre_id):
        page = request.query_params.get("page", 1)

        return Response(movie_service.get_movies_by_genre(genre_id, page))


class MovieDetailsView(TMDBProxyView):
    def get(self, request, movie_id):
        return Response(movie_service.get_movie_details(movie_id))


class SimilarMoviesView(TMDBProxyView):
    def get(self, request, movie_id):
        return Response(movie_service.get_similar_movies(movie_id))


class MovieVideosView(TMDBProxyView):
    def get(self, request, movie_id):
        return Response(movie_service.get_movie_videos(movie_id))


class MovieReviewsView(TMDBProxyView):
    def get(self, request, movie_id):
        return Response(movie_service.get_movie_reviews(movie_id))


class MovieCreditsView(TMDBProxyView):
    def get(self, request, movie_id):
        return Response(movie_service.get_movie_credits(movie_id))


class ActorDetailsView(TMDBProxyView):
    def get(self, request, actor_id):
        return Response(movie_service.get_actor_details(actor_id))


class ActorMoviesView(TMDBProxyView):
    def get(self, request, actor_id):
        return Response(movie_service.get_actor_movies(actor_id))
