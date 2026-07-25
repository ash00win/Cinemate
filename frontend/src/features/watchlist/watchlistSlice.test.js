import { describe, expect, it } from "vitest";

import watchlistReducer, {
  createWatchlistItem,
  deleteWatchlistItem,
  getWatchlist,
} from "./watchlistSlice";

const INITIAL = { items: [], loading: false, error: null };

const ROW = (tmdbMovieId) => ({
  id: tmdbMovieId,
  tmdb_movie_id: tmdbMovieId,
  movie: { id: tmdbMovieId, title: `Movie ${tmdbMovieId}` },
});

describe("watchlistSlice", () => {
  it("stores the fetched rows", () => {
    const state = watchlistReducer(
      { ...INITIAL, loading: true },
      { type: getWatchlist.fulfilled.type, payload: [ROW(1), ROW(2)] },
    );

    expect(state.loading).toBe(false);
    expect(state.items).toHaveLength(2);
  });

  it("puts a newly added movie at the top", () => {
    const state = watchlistReducer(
      { ...INITIAL, items: [ROW(1)] },
      { type: createWatchlistItem.fulfilled.type, payload: ROW(2) },
    );

    expect(state.items.map((row) => row.tmdb_movie_id)).toEqual([2, 1]);
  });

  it("ignores an add for a movie already on the list", () => {
    const state = watchlistReducer(
      { ...INITIAL, items: [ROW(1)] },
      { type: createWatchlistItem.fulfilled.type, payload: ROW(1) },
    );

    expect(state.items).toHaveLength(1);
  });

  it("removes by tmdb id, which is what the delete thunk returns", () => {
    const state = watchlistReducer(
      { ...INITIAL, items: [ROW(1), ROW(2)] },
      { type: deleteWatchlistItem.fulfilled.type, payload: 1 },
    );

    expect(state.items.map((row) => row.tmdb_movie_id)).toEqual([2]);
  });

  it("surfaces a fetch failure", () => {
    const state = watchlistReducer(
      { ...INITIAL, loading: true },
      {
        type: getWatchlist.rejected.type,
        payload: "Failed to fetch watchlist",
      },
    );

    expect(state.loading).toBe(false);
    expect(state.error).toBe("Failed to fetch watchlist");
  });
});
