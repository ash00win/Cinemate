import { createApi } from "@reduxjs/toolkit/query/react";

import { axiosBaseQuery } from "./axiosBaseQuery";

/**
 * Saved side-by-side comparisons.
 *
 * Written with RTK Query's tag invalidation rather than hand-rolled reducers:
 * every mutation here changes the same list, so one tag keeps the page correct
 * without any local cache bookkeeping.
 */
export const comparisonsApi = createApi({
  reducerPath: "comparisonsApi",

  baseQuery: axiosBaseQuery(),

  tagTypes: ["Comparison"],

  endpoints: (builder) => ({
    getComparisons: builder.query({
      query: () => ({ url: "/comparisons/" }),
      providesTags: ["Comparison"],
    }),

    createComparison: builder.mutation({
      query: (title) => ({
        url: "/comparisons/",
        method: "POST",
        data: { title },
      }),
      invalidatesTags: ["Comparison"],
    }),

    deleteComparison: builder.mutation({
      query: (comparisonId) => ({
        url: `/comparisons/${comparisonId}/`,
        method: "DELETE",
      }),
      invalidatesTags: ["Comparison"],
    }),

    addMovieToComparison: builder.mutation({
      query: ({ comparisonId, tmdbMovieId }) => ({
        url: `/comparisons/${comparisonId}/movies/`,
        method: "POST",
        data: { tmdb_movie_id: tmdbMovieId },
      }),
      invalidatesTags: ["Comparison"],
    }),

    removeMovieFromComparison: builder.mutation({
      query: ({ comparisonId, tmdbMovieId }) => ({
        url: `/comparisons/${comparisonId}/movies/${tmdbMovieId}/`,
        method: "DELETE",
      }),
      invalidatesTags: ["Comparison"],
    }),
  }),
});

export const {
  useGetComparisonsQuery,
  useCreateComparisonMutation,
  useDeleteComparisonMutation,
  useAddMovieToComparisonMutation,
  useRemoveMovieFromComparisonMutation,
} = comparisonsApi;
