import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Route, Routes } from "react-router-dom";

import { renderWithProviders } from "../test/utils";
import ProtectedRoute from "./ProtectedRoute";

function renderAt(route, preloadedState) {
  return renderWithProviders(
    <Routes>
      <Route path="/login" element={<p>Login page</p>} />
      <Route
        path="/watchlist"
        element={
          <ProtectedRoute>
            <p>Secret watchlist</p>
          </ProtectedRoute>
        }
      />
    </Routes>,
    { route, preloadedState },
  );
}

describe("ProtectedRoute", () => {
  it("redirects to login when there is no token", () => {
    renderAt("/watchlist", { auth: { token: null } });

    expect(screen.getByText("Login page")).toBeInTheDocument();
    expect(screen.queryByText("Secret watchlist")).not.toBeInTheDocument();
  });

  it("renders the guarded page when a token is present", () => {
    renderAt("/watchlist", { auth: { token: "abc" } });

    expect(screen.getByText("Secret watchlist")).toBeInTheDocument();
  });
});
