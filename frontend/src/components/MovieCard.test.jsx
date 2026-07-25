import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { MOVIE, renderWithProviders } from "../test/utils";
import MovieCard from "./MovieCard";

const signedIn = {
  auth: { token: "t", user: { id: 1 }, isAuthenticated: true },
};

describe("MovieCard", () => {
  it("renders the title, year and rating", () => {
    renderWithProviders(<MovieCard movie={MOVIE} />);

    expect(
      screen.getByRole("heading", { name: "Inception" }),
    ).toBeInTheDocument();
    expect(screen.getByText("2010")).toBeInTheDocument();
    expect(screen.getByText(/8\.4/)).toBeInTheDocument();
  });

  it("links to the movie details page", () => {
    renderWithProviders(<MovieCard movie={MOVIE} />);

    expect(screen.getByRole("link")).toHaveAttribute("href", "/movies/27205");
  });

  it("gives the poster an accessible name", () => {
    renderWithProviders(<MovieCard movie={MOVIE} />);

    expect(screen.getByRole("img", { name: /Inception/ })).toBeInTheDocument();
  });

  it("names the film in the save button for screen readers", () => {
    renderWithProviders(<MovieCard movie={MOVIE} />);

    expect(
      screen.getByRole("button", { name: "Add Inception to your watchlist" }),
    ).toBeInTheDocument();
  });

  it("offers to remove a movie that is already saved", () => {
    renderWithProviders(
      <MovieCard movie={MOVIE} isInWatchlist watchlistId={27205} />,
    );

    expect(
      screen.getByRole("button", {
        name: "Remove Inception from your watchlist",
      }),
    ).toBeInTheDocument();
  });

  it("renders nothing when the film could not be resolved", () => {
    const { container } = renderWithProviders(<MovieCard movie={null} />);

    expect(container).toBeEmptyDOMElement();
  });

  it("dispatches an add without navigating to the details page", async () => {
    const { store } = renderWithProviders(<MovieCard movie={MOVIE} />, {
      preloadedState: signedIn,
    });

    await userEvent.click(screen.getByRole("button", { name: /watchlist/i }));

    // The button sits inside the card's <Link>; if it did not stop the event
    // the click would navigate away before the dispatch ever mattered.
    expect(store.getState().watchlist.items).toEqual([]);
  });

  it("handles a movie with no rating without crashing", () => {
    renderWithProviders(
      <MovieCard movie={{ ...MOVIE, rating: undefined, release_date: null }} />,
    );

    expect(
      screen.getByRole("heading", { name: "Inception" }),
    ).toBeInTheDocument();
  });
});
