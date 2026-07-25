import { createApi } from "@reduxjs/toolkit/query/react";

import { axiosBaseQuery } from "./axiosBaseQuery";

/**
 * Every read of the movie catalogue.
 *
 * This replaces movieSlice, searchSlice and actorSlice — roughly 470 lines of
 * hand-written thunks, loading flags and reducers that all did the same three
 * things. RTK Query also dedupes in-flight requests and caches by argument, so
 * navigating back to the homepage no longer refetches four listings that were
 * fetched a second ago.
 */
export const moviesApi = createApi({
  reducerPath: "moviesApi",

  baseQuery: axiosBaseQuery(),

  // The catalogue is read-only and changes upstream, not through us, so time is
  // the only sensible invalidation signal. The backend caches these for an hour
  // anyway; this just avoids re-asking it on every mount.
  keepUnusedDataFor: 300,

  endpoints: (builder) => ({
    getTrendingMovies: builder.query({
      query: (page = 1) => ({ url: "/movies/trending/", params: { page } }),
    }),

    getPopularMovies: builder.query({
      query: (page = 1) => ({ url: "/movies/popular/", params: { page } }),
    }),

    getTopRatedMovies: builder.query({
      query: () => ({ url: "/movies/top-rated/" }),
    }),

    getUpcomingMovies: builder.query({
      query: () => ({ url: "/movies/upcoming/" }),
    }),

    getMoviesByGenre: builder.query({
      query: ({ genreId, page = 1 }) => ({
        url: `/movies/genre/${genreId}/`,
        params: { page },
      }),
    }),

    searchMovies: builder.query({
      // params, not string interpolation — a title with & or # in it would
      // otherwise be cut short at that character.
      query: (q) => ({ url: "/movies/search/", params: { q } }),
    }),

    getMovieDetails: builder.query({
      query: (movieId) => ({ url: `/movies/${movieId}/` }),
    }),

    getSimilarMovies: builder.query({
      query: (movieId) => ({ url: `/movies/${movieId}/similar/` }),
    }),

    getMovieVideos: builder.query({
      query: (movieId) => ({ url: `/movies/${movieId}/videos/` }),
    }),

    getMovieReviews: builder.query({
      query: (movieId) => ({ url: `/movies/${movieId}/reviews/` }),
    }),

    getMovieCredits: builder.query({
      query: (movieId) => ({ url: `/movies/${movieId}/credits/` }),
    }),

    getActorDetails: builder.query({
      query: (actorId) => ({ url: `/movies/actors/${actorId}/` }),
    }),

    getActorMovies: builder.query({
      query: (actorId) => ({ url: `/movies/actors/${actorId}/movies/` }),
    }),
  }),
});

export const {
  useGetTrendingMoviesQuery,
  useGetPopularMoviesQuery,
  useGetTopRatedMoviesQuery,
  useGetUpcomingMoviesQuery,
  useGetMoviesByGenreQuery,
  useSearchMoviesQuery,
  useLazySearchMoviesQuery,
  useGetMovieDetailsQuery,
  useGetSimilarMoviesQuery,
  useGetMovieVideosQuery,
  useGetMovieReviewsQuery,
  useGetMovieCreditsQuery,
  useGetActorDetailsQuery,
  useGetActorMoviesQuery,
} = moviesApi;
