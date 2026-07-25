from django.urls import path

from .views import (
    ActorDetailsView,
    ActorMoviesView,
    MovieCreditsView,
    MovieDetailsView,
    MovieReviewsView,
    MoviesByGenreView,
    MovieVideosView,
    PopularMoviesView,
    SearchMoviesView,
    SimilarMoviesView,
    TopRatedMoviesView,
    TrendingMoviesView,
    UpcomingMoviesView,
)

urlpatterns = [
    # Static segments first: "search/" would otherwise be shadowed by nothing,
    # but keeping the fixed paths above the <int:> ones makes the ordering
    # obvious to the next reader.
    path("trending/", TrendingMoviesView.as_view(), name="trending-movies"),
    path("popular/", PopularMoviesView.as_view(), name="popular-movies"),
    path("top-rated/", TopRatedMoviesView.as_view(), name="top-rated-movies"),
    path("upcoming/", UpcomingMoviesView.as_view(), name="upcoming-movies"),
    path("search/", SearchMoviesView.as_view(), name="search-movies"),
    path(
        "genre/<int:genre_id>/",
        MoviesByGenreView.as_view(),
        name="movies-by-genre",
    ),
    path(
        "actors/<int:actor_id>/",
        ActorDetailsView.as_view(),
        name="actor-details",
    ),
    path(
        "actors/<int:actor_id>/movies/",
        ActorMoviesView.as_view(),
        name="actor-movies",
    ),
    path("<int:movie_id>/", MovieDetailsView.as_view(), name="movie-details"),
    path(
        "<int:movie_id>/similar/",
        SimilarMoviesView.as_view(),
        name="similar-movies",
    ),
    path(
        "<int:movie_id>/videos/",
        MovieVideosView.as_view(),
        name="movie-videos",
    ),
    path(
        "<int:movie_id>/reviews/",
        MovieReviewsView.as_view(),
        name="movie-reviews",
    ),
    path(
        "<int:movie_id>/credits/",
        MovieCreditsView.as_view(),
        name="movie-credits",
    ),
]
