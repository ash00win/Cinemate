import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import ErrorBoundary from "./ErrorBoundary";

function Boom() {
  throw new Error("kaboom");
}

beforeEach(() => {
  // React logs the caught error itself; silencing it keeps the run readable.
  vi.spyOn(console, "error").mockImplementation(() => {});
});

describe("ErrorBoundary", () => {
  it("renders its children when nothing throws", () => {
    render(
      <ErrorBoundary>
        <p>All good</p>
      </ErrorBoundary>,
    );

    expect(screen.getByText("All good")).toBeInTheDocument();
  });

  it("shows a recoverable message instead of a blank screen", () => {
    render(
      <ErrorBoundary>
        <Boom />
      </ErrorBoundary>,
    );

    expect(screen.getByRole("alert")).toBeInTheDocument();
    expect(screen.getByText(/Something broke on our end/)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /Back to home/ }),
    ).toBeInTheDocument();
  });

  it("does not leak the raw error text to the user", () => {
    render(
      <ErrorBoundary>
        <Boom />
      </ErrorBoundary>,
    );

    expect(screen.queryByText(/kaboom/)).not.toBeInTheDocument();
  });
});
