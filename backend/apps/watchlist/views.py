from rest_framework import generics, permissions, serializers, status
from rest_framework.response import Response

from apps.movies.services.movie_service import get_movie_summaries

from .models import Watchlist
from .serializers import WatchlistSerializer


class WatchlistListCreateView(generics.ListCreateAPIView):
    serializer_class = WatchlistSerializer

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user)

    def list(self, request, *args, **kwargs):
        rows = self.get_queryset()

        serializer = self.get_serializer(
            rows,
            many=True,
            # Resolve every film in one batched, cache-first call rather than
            # letting each row fetch its own.
            context={
                **self.get_serializer_context(),
                "movie_summaries": get_movie_summaries(
                    rows.values_list("tmdb_movie_id", flat=True)
                ),
            },
        )

        return Response(serializer.data)

    def perform_create(self, serializer):
        tmdb_movie_id = serializer.validated_data["tmdb_movie_id"]

        exists = Watchlist.objects.filter(
            user=self.request.user,
            tmdb_movie_id=tmdb_movie_id,
        ).exists()

        if exists:
            raise serializers.ValidationError(
                {"error": ("Movie already exists " "in watchlist")}
            )

        serializer.save(user=self.request.user)


class WatchlistDeleteView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    lookup_field = "tmdb_movie_id"

    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        movie_id = kwargs.get("tmdb_movie_id")

        deleted_count, _ = Watchlist.objects.filter(
            user=request.user,
            tmdb_movie_id=movie_id,
        ).delete()

        if deleted_count == 0:
            return Response(
                {"error": "Movie not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {"message": "Movie removed"},
            status=status.HTTP_200_OK,
        )
