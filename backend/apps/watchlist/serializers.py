from rest_framework import serializers

from apps.movies.services.movie_service import get_movie_summaries

from .models import Watchlist


class WatchlistSerializer(serializers.ModelSerializer):
    movie = serializers.SerializerMethodField()

    class Meta:
        model = Watchlist
        fields = [
            "id",
            "tmdb_movie_id",
            "movie",
            "created_at",
        ]

    def get_movie(self, obj):
        # The list view puts every row's summary in the context up front. This
        # method used to call TMDB itself, which meant one upstream HTTP request
        # per row, made serially, inside the response.
        summaries = self.context.get("movie_summaries")

        if summaries is None:
            summaries = get_movie_summaries([obj.tmdb_movie_id])

        return summaries.get(obj.tmdb_movie_id)
