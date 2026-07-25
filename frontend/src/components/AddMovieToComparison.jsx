import { useMemo, useState } from "react";

import debounce from "lodash/debounce";
import toast from "react-hot-toast";

import { useLazySearchMoviesQuery } from "../api/moviesApi";
import { useAddMovieToComparisonMutation } from "../api/comparisonsApi";
import { describeQueryError } from "../api/axiosBaseQuery";

/** Search TMDB and attach a result to a comparison. */
function AddMovieToComparison({ comparisonId, existingIds }) {
  const [query, setQuery] = useState("");

  const [runSearch, { data, isFetching }] = useLazySearchMoviesQuery();

  const [addMovie, { isLoading: isAdding }] = useAddMovieToComparisonMutation();

  const debouncedSearch = useMemo(
    () =>
      debounce((value) => {
        if (value.trim()) runSearch(value.trim(), true);
      }, 400),
    [runSearch],
  );

  const results = (data?.results ?? [])
    .filter((movie) => !existingIds.includes(movie.id))
    .slice(0, 6);

  const handleAdd = async (movie) => {
    try {
      await addMovie({ comparisonId, tmdbMovieId: movie.id }).unwrap();

      toast.success(`Added ${movie.title}`);

      setQuery("");
    } catch (error) {
      toast.error(describeQueryError(error, "Could not add that film."));
    }
  };

  return (
    <div className="space-y-4">
      <label
        htmlFor={`add-movie-${comparisonId}`}
        className="block text-sm font-semibold text-slate-300"
      >
        Add a film to this comparison
      </label>

      <input
        id={`add-movie-${comparisonId}`}
        type="search"
        value={query}
        placeholder="Search by title..."
        onChange={(event) => {
          setQuery(event.target.value);

          debouncedSearch(event.target.value);
        }}
        className="w-full rounded-2xl border border-slate-700 bg-slate-900 px-5 py-3 text-white placeholder:text-slate-500 outline-none transition focus:border-red-500"
      />

      {isFetching && <p className="text-sm text-slate-400">Searching…</p>}

      {!!results.length && (
        <ul className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
          {results.map((movie) => (
            <li key={movie.id}>
              <button
                onClick={() => handleAdd(movie)}
                disabled={isAdding}
                className="w-full overflow-hidden rounded-2xl border border-slate-700 bg-slate-900 text-left transition hover:border-red-500 disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-500"
              >
                <img
                  src={movie.poster_url}
                  alt=""
                  className="aspect-[2/3] w-full object-cover"
                />

                <span className="line-clamp-2 block p-3 text-xs font-semibold text-white">
                  {movie.title}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default AddMovieToComparison;
