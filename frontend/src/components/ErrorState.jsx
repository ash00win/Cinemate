import { describeQueryError } from "../api/axiosBaseQuery";

/**
 * A failure the user can read and act on.
 *
 * The pages used to render `JSON.stringify(error)` straight onto the screen,
 * which showed a serialised DRF payload to someone who just wanted their
 * watchlist.
 */
function ErrorState({
  title = "Something went wrong",
  error,
  onRetry,
  compact,
}) {
  const message = describeQueryError(error);

  return (
    <div
      role="alert"
      className={`flex flex-col items-center justify-center rounded-3xl border border-dashed border-slate-700 bg-slate-900/60 px-6 text-center ${
        compact ? "py-10" : "min-h-[420px] py-16"
      }`}
    >
      <div className="mb-4 text-5xl" aria-hidden="true">
        🎞️
      </div>

      <h2 className="text-2xl font-bold text-white">{title}</h2>

      {message && (
        <p className="mt-3 max-w-md text-base leading-7 text-slate-400">
          {message}
        </p>
      )}

      {onRetry && (
        <button
          onClick={onRetry}
          className="mt-6 rounded-2xl bg-red-500 px-6 py-3 text-sm font-semibold text-white transition hover:bg-red-600 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-400"
        >
          Try again
        </button>
      )}
    </div>
  );
}

export default ErrorState;
