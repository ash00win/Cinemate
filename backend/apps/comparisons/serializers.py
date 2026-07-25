from rest_framework import serializers

from apps.movies.services.movie_service import get_movie_summaries

from .models import (
    Comparison,
    ComparisonMovie,
)


class ComparisonMovieSerializer(serializers.ModelSerializer):
    movie = serializers.SerializerMethodField()

    class Meta:
        model = ComparisonMovie

        fields = [
            "id",
            "tmdb_movie_id",
            "movie",
        ]

    def get_movie(self, obj):
        summaries = self.context.get("movie_summaries")

        if summaries is None:
            summaries = get_movie_summaries([obj.tmdb_movie_id])

        return summaries.get(obj.tmdb_movie_id)


class ComparisonSerializer(serializers.ModelSerializer):
    movies = ComparisonMovieSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = Comparison

        fields = [
            "id",
            "title",
            "movies",
            "created_at",
        ]

    @staticmethod
    def build_context(comparisons, base_context=None):
        """
        Pre-resolve every film across every comparison in one batched call.

        A comparison list is doubly nested — comparisons, then movies within
        each — so leaving each leaf to fetch itself is the worst case for the
        N+1 the batch exists to remove.
        """
        movie_ids = [
            movie.tmdb_movie_id
            for comparison in comparisons
            for movie in comparison.movies.all()
        ]

        return {
            **(base_context or {}),
            "movie_summaries": get_movie_summaries(movie_ids),
        }
