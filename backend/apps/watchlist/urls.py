from django.urls import path

from .views import (
    WatchlistDeleteView,
    WatchlistListCreateView,
)

urlpatterns = [
    path(
        "",
        WatchlistListCreateView.as_view(),
        name="watchlist-list-create",
    ),
    path(
        "<int:tmdb_movie_id>/",
        WatchlistDeleteView.as_view(),
        name="watchlist-delete",
    ),
]
