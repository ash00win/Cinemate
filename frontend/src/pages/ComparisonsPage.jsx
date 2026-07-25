import { useState } from "react";

import toast from "react-hot-toast";

import { describeQueryError } from "../api/axiosBaseQuery";
import {
  useCreateComparisonMutation,
  useDeleteComparisonMutation,
  useGetComparisonsQuery,
  useRemoveMovieFromComparisonMutation,
} from "../api/comparisonsApi";

import AddMovieToComparison from "../components/AddMovieToComparison";
import ComparisonTable from "../components/ComparisonTable";
import ErrorState from "../components/ErrorState";

function ComparisonsPage() {
  const [title, setTitle] = useState("");

  const {
    data: comparisons = [],
    isLoading,
    isError,
    error,
    refetch,
  } = useGetComparisonsQuery();

  const [createComparison, { isLoading: isCreating }] =
    useCreateComparisonMutation();

  const [deleteComparison] = useDeleteComparisonMutation();

  const [removeMovie, { isLoading: isRemoving }] =
    useRemoveMovieFromComparisonMutation();

  const handleCreate = async (event) => {
    event.preventDefault();

    const trimmed = title.trim();

    if (!trimmed) return;

    try {
      await createComparison(trimmed).unwrap();

      setTitle("");

      toast.success("Comparison created");
    } catch (createError) {
      toast.error(
        describeQueryError(createError, "Could not create that comparison."),
      );
    }
  };

  const handleDelete = async (comparison) => {
    try {
      await deleteComparison(comparison.id).unwrap();

      toast.success(`Deleted "${comparison.title}"`);
    } catch (deleteError) {
      toast.error(describeQueryError(deleteError, "Could not delete that."));
    }
  };

  const handleRemoveMovie = async (comparisonId, tmdbMovieId) => {
    try {
      await removeMovie({ comparisonId, tmdbMovieId }).unwrap();
    } catch (removeError) {
      toast.error(describeQueryError(removeError, "Could not remove that."));
    }
  };

  return (
    <div className="min-h-screen bg-[#020817] text-white">
      <section className="bg-gradient-to-b from-[#06152d] to-[#020817]">
        <div className="mx-auto max-w-7xl px-6 py-12 md:px-10 lg:px-16">
          <p className="mb-4 text-sm font-semibold uppercase tracking-[0.3em] text-red-400">
            Side by side
          </p>

          <h1 className="text-5xl font-black tracking-tight text-white md:text-7xl">
            Comparisons
          </h1>

          <p className="mt-4 max-w-2xl text-lg text-slate-400">
            Line films up against each other and read the numbers together
            instead of across five open tabs.
          </p>

          {/* CREATE */}

          <form onSubmit={handleCreate} className="mt-8 flex max-w-xl gap-3">
            <label htmlFor="new-comparison" className="sr-only">
              Name for the new comparison
            </label>

            <input
              id="new-comparison"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="e.g. Nolan Showdown"
              className="flex-1 rounded-2xl border border-slate-700 bg-slate-900 px-5 py-3 text-white placeholder:text-slate-500 outline-none transition focus:border-red-500"
            />

            <button
              type="submit"
              disabled={isCreating || !title.trim()}
              className="rounded-2xl bg-red-500 px-6 py-3 font-semibold text-white transition hover:bg-red-600 disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-400"
            >
              {isCreating ? "Creating…" : "New comparison"}
            </button>
          </form>
        </div>
      </section>

      <div className="mx-auto max-w-7xl space-y-8 px-6 py-8 md:px-10 lg:px-16">
        {isLoading && (
          <div className="space-y-4" aria-busy="true">
            <div className="h-32 animate-pulse rounded-3xl bg-slate-900" />

            <div className="h-32 animate-pulse rounded-3xl bg-slate-900" />

            <span className="sr-only">Loading comparisons</span>
          </div>
        )}

        {isError && (
          <ErrorState
            title="We could not load your comparisons"
            error={error}
            onRetry={refetch}
          />
        )}

        {!isLoading && !isError && comparisons.length === 0 && (
          <div className="flex min-h-[320px] flex-col items-center justify-center rounded-[32px] border border-dashed border-slate-700 bg-slate-900/60 px-6 text-center">
            <div className="mb-6 text-7xl" aria-hidden="true">
              ⚖️
            </div>

            <h2 className="text-3xl font-black text-white">
              No comparisons yet
            </h2>

            <p className="mt-4 max-w-md text-lg leading-8 text-slate-400">
              Name one above, then add the films you are choosing between.
            </p>
          </div>
        )}

        {comparisons.map((comparison) => (
          <article
            key={comparison.id}
            className="space-y-6 rounded-[32px] border border-slate-800 bg-slate-900/60 p-6 md:p-8"
          >
            <header className="flex items-start justify-between gap-4">
              <div>
                <h2 className="text-2xl font-black text-white md:text-3xl">
                  {comparison.title}
                </h2>

                <p className="mt-1 text-sm text-slate-400">
                  {comparison.movies.length}{" "}
                  {comparison.movies.length === 1 ? "film" : "films"}
                </p>
              </div>

              <button
                onClick={() => handleDelete(comparison)}
                aria-label={`Delete the comparison ${comparison.title}`}
                className="rounded-xl border border-slate-700 px-4 py-2 text-sm font-semibold text-slate-300 transition hover:border-red-500 hover:text-red-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-500"
              >
                Delete
              </button>
            </header>

            <ComparisonTable
              entries={comparison.movies}
              isRemoving={isRemoving}
              onRemove={(tmdbMovieId) =>
                handleRemoveMovie(comparison.id, tmdbMovieId)
              }
            />

            <AddMovieToComparison
              comparisonId={comparison.id}
              existingIds={comparison.movies.map((row) => row.tmdb_movie_id)}
            />
          </article>
        ))}
      </div>
    </div>
  );
}

export default ComparisonsPage;
