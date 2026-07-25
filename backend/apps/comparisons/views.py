from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    Comparison,
    ComparisonMovie,
)
from .serializers import (
    ComparisonSerializer,
)


class ComparisonListCreateView(generics.ListCreateAPIView):
    serializer_class = ComparisonSerializer

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # prefetch_related keeps the nested movies to one extra query instead
        # of one per comparison.
        return Comparison.objects.filter(user=self.request.user).prefetch_related(
            "movies"
        )

    def list(self, request, *args, **kwargs):
        comparisons = list(self.get_queryset())

        serializer = self.get_serializer(
            comparisons,
            many=True,
            context=ComparisonSerializer.build_context(
                comparisons, self.get_serializer_context()
            ),
        )

        return Response(serializer.data)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ComparisonDeleteView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Comparison.objects.filter(user=self.request.user)


class AddMovieToComparisonView(generics.CreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(
        self,
        request,
        comparison_id,
    ):
        tmdb_movie_id = request.data.get("tmdb_movie_id")

        try:
            comparison = Comparison.objects.get(
                id=comparison_id,
                user=request.user,
            )

        except Comparison.DoesNotExist:
            return Response(
                {"error": "Comparison not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if not tmdb_movie_id:
            return Response(
                {"error": "tmdb_movie_id is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        exists = ComparisonMovie.objects.filter(
            comparison=comparison,
            tmdb_movie_id=tmdb_movie_id,
        ).exists()

        if exists:
            return Response(
                {"error": ("Movie already added")},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ComparisonMovie.objects.create(
            comparison=comparison,
            tmdb_movie_id=tmdb_movie_id,
        )

        serializer = ComparisonSerializer(comparison)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )


class RemoveMovieFromComparisonView(APIView):
    """
    Detach one movie from a comparison.

    Scoped through the caller's own comparisons, so a movie id belonging to
    someone else's comparison reads as "not there" rather than as a permission
    error — which is also what stops it from being deleted.
    """

    permission_classes = [permissions.IsAuthenticated]

    def delete(
        self,
        request,
        comparison_id,
        tmdb_movie_id,
    ):
        deleted_count, _ = ComparisonMovie.objects.filter(
            comparison__id=comparison_id,
            comparison__user=request.user,
            tmdb_movie_id=tmdb_movie_id,
        ).delete()

        if deleted_count == 0:
            return Response(
                {"error": "Movie not in this comparison"},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(status=status.HTTP_204_NO_CONTENT)
