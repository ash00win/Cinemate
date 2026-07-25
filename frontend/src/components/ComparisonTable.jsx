import { Link } from "react-router-dom";

/**
 * The films in one comparison, side by side.
 *
 * A real <table> rather than a grid of divs: the whole point is reading a
 * single attribute across several films, which is exactly what a screen
 * reader's row navigation gives you for free.
 */

const ROWS = [
  {
    label: "Rating",
    render: (movie) =>
      movie.rating ? `★ ${movie.rating.toFixed(1)}` : "Not rated",
  },
  {
    label: "Votes",
    render: (movie) => (movie.vote_count ?? 0).toLocaleString(),
  },
  {
    label: "Runtime",
    render: (movie) => (movie.runtime ? `${movie.runtime} min` : "—"),
  },
  {
    label: "Released",
    render: (movie) => movie.release_date || "—",
  },
  {
    label: "Language",
    render: (movie) => movie.original_language?.toUpperCase() || "—",
  },
  {
    label: "Status",
    render: (movie) => movie.status || "—",
  },
];

/** Index of the highest value, or null when nothing stands out. */
function bestIndex(entries, readValue) {
  const values = entries.map((entry) => readValue(entry.movie) ?? 0);

  const highest = Math.max(...values);

  if (!highest) return null;

  // A tie means no single film wins, so nothing is highlighted.
  return values.filter((value) => value === highest).length === 1
    ? values.indexOf(highest)
    : null;
}

function ComparisonTable({ entries, onRemove, isRemoving }) {
  if (!entries.length) {
    return (
      <p className="rounded-2xl border border-dashed border-slate-700 bg-slate-900/60 p-8 text-center text-slate-400">
        No films yet — search below to add the first one.
      </p>
    );
  }

  const bestRating = bestIndex(entries, (movie) => movie.rating);

  return (
    // Wide tables scroll inside their own container so the page body never
    // scrolls sideways on a phone.
    <div className="overflow-x-auto">
      <table className="w-full min-w-[520px] border-collapse text-left">
        <caption className="sr-only">
          Films in this comparison, compared by rating, votes, runtime, release
          date, language and status
        </caption>

        <thead>
          <tr>
            <th scope="col" className="w-32 p-3 text-sm text-slate-400">
              <span className="sr-only">Attribute</span>
            </th>

            {entries.map(({ id, tmdb_movie_id: tmdbId, movie }) => (
              <th key={id} scope="col" className="p-3 align-top">
                <Link
                  to={`/movies/${tmdbId}`}
                  className="block rounded-xl focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-500"
                >
                  <img
                    src={movie.poster_url}
                    alt=""
                    className="mb-3 aspect-[2/3] w-full max-w-[150px] rounded-xl object-cover"
                  />

                  <span className="line-clamp-2 text-sm font-bold text-white">
                    {movie.title}
                  </span>
                </Link>

                <button
                  onClick={() => onRemove(tmdbId)}
                  disabled={isRemoving}
                  aria-label={`Remove ${movie.title} from this comparison`}
                  className="mt-2 rounded-lg px-2 py-1 text-xs font-semibold text-red-400 transition hover:text-red-300 disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-500"
                >
                  Remove
                </button>
              </th>
            ))}
          </tr>
        </thead>

        <tbody>
          {ROWS.map((row) => (
            <tr key={row.label} className="border-t border-slate-800">
              <th
                scope="row"
                className="p-3 text-sm font-semibold text-slate-400"
              >
                {row.label}
              </th>

              {entries.map((entry, index) => (
                <td
                  key={entry.id}
                  className={`p-3 text-sm ${
                    row.label === "Rating" && index === bestRating
                      ? "font-bold text-yellow-300"
                      : "text-slate-200"
                  }`}
                >
                  {row.render(entry.movie)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default ComparisonTable;
