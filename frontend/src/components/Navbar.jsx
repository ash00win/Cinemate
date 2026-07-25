import { Link, useLocation, useNavigate } from "react-router-dom";

import { useDispatch, useSelector } from "react-redux";

import { useEffect, useState, useMemo, useRef } from "react";

import debounce from "lodash/debounce";

import { useLazySearchMoviesQuery } from "../api/moviesApi";

import { logout } from "../features/auth/authSlice";

function Navbar() {
  const dispatch = useDispatch();

  const navigate = useNavigate();

  const location = useLocation();

  const { token } = useSelector((state) => state.auth);

  const urlQuery = new URLSearchParams(location.search).get("q") || "";

  const [searchQuery, setSearchQuery] = useState(urlQuery);

  const [showSuggestions, setShowSuggestions] = useState(false);

  // preferCacheValue: retyping a query that was just searched costs nothing.
  const [runSearch, { data: suggestionData, isFetching: loadingSuggestions }] =
    useLazySearchMoviesQuery();

  const suggestions = (suggestionData?.results ?? []).slice(0, 5);

  const searchRef = useRef(null);

  // Keep the box in step with the URL (back button, a shared /search?q= link)
  // without mirroring it in an effect. Adjusting state during render like this
  // is React's documented pattern for "reset state when a value changes"; the
  // effect version fires a second render pass every navigation.
  const [syncedQuery, setSyncedQuery] = useState(urlQuery);

  if (urlQuery !== syncedQuery) {
    setSyncedQuery(urlQuery);

    setSearchQuery(urlQuery);
  }

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (searchRef.current && !searchRef.current.contains(event.target)) {
        setShowSuggestions(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);

    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, []);

  const debouncedSearch = useMemo(
    () =>
      debounce((query) => {
        if (!query.trim()) {
          setShowSuggestions(false);

          return;
        }

        // A failed lookup is not worth interrupting the user for: the dropdown
        // simply stays empty and they can still submit the form.
        runSearch(query.trim(), true);

        setShowSuggestions(true);
      }, 500),

    [runSearch],
  );

  // Without this a pending debounce fires after unmount and sets state on a
  // dead component.
  useEffect(() => () => debouncedSearch.cancel(), [debouncedSearch]);

  const handleLogout = () => {
    dispatch(logout());

    navigate("/login");
  };

  const handleSearch = (e) => {
    e.preventDefault();

    const trimmedQuery = searchQuery.trim();

    if (!trimmedQuery) return;

    setShowSuggestions(false);

    navigate(`/search?q=${encodeURIComponent(trimmedQuery)}`);
  };

  const handleInputChange = (e) => {
    const value = e.target.value;

    setSearchQuery(value);

    debouncedSearch(value);
  };

  const handleSuggestionClick = (movieId) => {
    setShowSuggestions(false);

    setSearchQuery("");

    navigate(`/movies/${movieId}`);
  };

  return (
    <header className="fixed left-0 top-0 z-50 w-full border-b border-white/10 bg-black/30 backdrop-blur-xl">
      <div className="mx-auto flex max-w-[1920px] items-center justify-between px-6 py-4 lg:px-14">
        {/* LOGO */}

        <Link
          to="/"
          className="text-3xl font-black tracking-tight text-grey-500 transition hover:scale-[1.02]"
        >
          Cinemate
        </Link>

        <div className="flex items-center gap-5">
          {/* SEARCH */}

          <div className="relative hidden md:block" ref={searchRef}>
            <form onSubmit={handleSearch} role="search">
              <label htmlFor="navbar-search" className="sr-only">
                Search movies
              </label>

              <input
                id="navbar-search"
                type="search"
                placeholder="Search movies..."
                value={searchQuery}
                onChange={handleInputChange}
                onFocus={() => {
                  if (suggestions.length > 0) {
                    setShowSuggestions(true);
                  }
                }}
                className="w-72 rounded-2xl border border-white/10 bg-white/10 px-5 py-3 text-sm text-white placeholder:text-white/50 outline-none backdrop-blur-xl transition focus:border-white/20"
              />
            </form>

            {/* SUGGESTIONS */}

            {showSuggestions && (
              <div className="absolute left-0 top-16 z-50 w-full overflow-hidden rounded-2xl border border-white/10 bg-[#0f172a]/95 shadow-2xl backdrop-blur-xl">
                {loadingSuggestions ? (
                  <div className="p-4 text-sm text-slate-400">Searching...</div>
                ) : suggestions.length > 0 ? (
                  suggestions.map((movie) => (
                    <button
                      key={movie.id}
                      onClick={() => handleSuggestionClick(movie.id)}
                      className="flex w-full items-center gap-3 border-b border-white/5 px-4 py-3 text-left transition hover:bg-white/5"
                    >
                      <img
                        src={movie.poster_url}
                        alt={movie.title}
                        className="h-14 w-10 rounded-md object-cover"
                      />

                      <div>
                        <p className="font-medium text-white">{movie.title}</p>

                        <p className="text-sm text-slate-400">
                          {movie.release_date?.slice(0, 4)}
                        </p>
                      </div>
                    </button>
                  ))
                ) : (
                  <div className="p-4 text-sm text-slate-400">
                    No movies found.
                  </div>
                )}
              </div>
            )}
          </div>

          {/* NAVIGATION */}

          <nav className="flex items-center gap-3">
            <Link
              to="/"
              className="rounded-2xl border border-white/10 bg-white/10 px-5 py-3 text-sm font-semibold text-white backdrop-blur-xl transition hover:bg-white/20"
            >
              Home
            </Link>

            {/* Both of these are behind ProtectedRoute, so showing them while
                signed out only sends the user to a login they cannot skip. */}
            {token && (
              <>
                <Link
                  to="/watchlist"
                  className="rounded-2xl border border-white/10 bg-white/10 px-5 py-3 text-sm font-semibold text-white backdrop-blur-xl transition hover:bg-white/20"
                >
                  Watchlist
                </Link>

                <Link
                  to="/comparisons"
                  className="rounded-2xl border border-white/10 bg-white/10 px-5 py-3 text-sm font-semibold text-white backdrop-blur-xl transition hover:bg-white/20"
                >
                  Compare
                </Link>
              </>
            )}

            {!token ? (
              <>
                <Link
                  to="/register"
                  className="rounded-2xl border border-white/10 bg-white/10 px-5 py-3 text-sm font-semibold text-white backdrop-blur-xl transition hover:bg-white/20"
                >
                  Register
                </Link>

                <Link
                  to="/login"
                  className="rounded-2xl border border-white/10 bg-white/10 px-5 py-3 text-sm font-semibold text-white backdrop-blur-xl transition hover:bg-white/20"
                >
                  Login
                </Link>
              </>
            ) : (
              <button
                onClick={handleLogout}
                className="rounded-2xl bg-gray-300 px-5 py-3 text-sm font-semibold text-black transition hover:bg-gray-200"
              >
                Logout
              </button>
            )}
          </nav>
        </div>
      </div>
    </header>
  );
}

export default Navbar;
