from django.urls import path

from .views import (
    AddMovieToComparisonView,
    ComparisonDeleteView,
    ComparisonListCreateView,
    RemoveMovieFromComparisonView,
)

urlpatterns = [
    path(
        "",
        ComparisonListCreateView.as_view(),
        name="comparison-list-create",
    ),
    path(
        "<int:pk>/",
        ComparisonDeleteView.as_view(),
        name="comparison-delete",
    ),
    path(
        "<int:comparison_id>/movies/",
        AddMovieToComparisonView.as_view(),
        name="comparison-add-movie",
    ),
    path(
        "<int:comparison_id>/movies/<int:tmdb_movie_id>/",
        RemoveMovieFromComparisonView.as_view(),
        name="comparison-remove-movie",
    ),
]
