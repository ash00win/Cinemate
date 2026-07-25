import MovieCardSkeleton from "./MovieCardSkeleton";

/** Placeholder for a horizontally scrolling row while its query is in flight. */
function MovieRowSkeleton({ title, count = 6 }) {
  return (
    <section className="space-y-5" aria-busy="true">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-white md:text-3xl">{title}</h2>
      </div>

      <div className="scrollbar-hide flex gap-5 overflow-x-auto pb-4">
        {Array.from({ length: count }).map((_, index) => (
          <div
            key={index}
            className="min-w-[180px] max-w-[180px] flex-shrink-0 md:min-w-[220px] md:max-w-[220px]"
          >
            <MovieCardSkeleton />
          </div>
        ))}
      </div>

      <span className="sr-only">Loading {title}</span>
    </section>
  );
}

export default MovieRowSkeleton;
