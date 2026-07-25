import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { renderWithProviders } from "../test/utils";
import ComparisonTable from "./ComparisonTable";

const entry = (id, overrides = {}) => ({
  id,
  tmdb_movie_id: id,
  movie: {
    id,
    title: `Movie ${id}`,
    poster_url: "https://image.tmdb.org/t/p/w500/p.jpg",
    rating: 7.0,
    vote_count: 100,
    runtime: 120,
    release_date: "2010-01-01",
    original_language: "en",
    status: "Released",
    ...overrides,
  },
});

describe("ComparisonTable", () => {
  it("invites the user to add a film when empty", () => {
    renderWithProviders(<ComparisonTable entries={[]} onRemove={() => {}} />);

    expect(screen.getByText(/No films yet/)).toBeInTheDocument();
  });

  it("renders one column per film and one row per attribute", () => {
    renderWithProviders(
      <ComparisonTable entries={[entry(1), entry(2)]} onRemove={() => {}} />,
    );

    expect(screen.getByRole("columnheader", { name: /Movie 1/ })).toBeVisible();
    expect(screen.getByRole("rowheader", { name: "Runtime" })).toBeVisible();
    expect(screen.getAllByText("120 min")).toHaveLength(2);
  });

  it("highlights the single highest rating", () => {
    renderWithProviders(
      <ComparisonTable
        entries={[entry(1, { rating: 6.1 }), entry(2, { rating: 8.9 })]}
        onRemove={() => {}}
      />,
    );

    const ratingRow = screen
      .getByRole("rowheader", { name: "Rating" })
      .closest("tr");

    const cells = within(ratingRow).getAllByRole("cell");

    expect(cells[1]).toHaveClass("text-yellow-300");
    expect(cells[0]).not.toHaveClass("text-yellow-300");
  });

  it("highlights nothing when the ratings tie", () => {
    renderWithProviders(
      <ComparisonTable
        entries={[entry(1, { rating: 8 }), entry(2, { rating: 8 })]}
        onRemove={() => {}}
      />,
    );

    const ratingRow = screen
      .getByRole("rowheader", { name: "Rating" })
      .closest("tr");

    within(ratingRow)
      .getAllByRole("cell")
      .forEach((cell) => expect(cell).not.toHaveClass("text-yellow-300"));
  });

  it("copes with missing metadata rather than crashing", () => {
    renderWithProviders(
      <ComparisonTable
        entries={[
          entry(1, {
            rating: null,
            runtime: null,
            release_date: null,
            original_language: null,
            status: null,
            vote_count: undefined,
          }),
        ]}
        onRemove={() => {}}
      />,
    );

    expect(screen.getByText("Not rated")).toBeInTheDocument();
    expect(screen.getAllByText("—").length).toBeGreaterThan(0);
  });

  it("names the film in each remove button for screen readers", async () => {
    const onRemove = vi.fn();

    renderWithProviders(
      <ComparisonTable entries={[entry(7)]} onRemove={onRemove} />,
    );

    await userEvent.click(
      screen.getByRole("button", {
        name: "Remove Movie 7 from this comparison",
      }),
    );

    expect(onRemove).toHaveBeenCalledWith(7);
  });
});
