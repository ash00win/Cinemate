import { configureStore } from "@reduxjs/toolkit";
import { render } from "@testing-library/react";
import { Provider } from "react-redux";
import { MemoryRouter } from "react-router-dom";

import authReducer from "../features/auth/authSlice";
import watchlistReducer from "../features/watchlist/watchlistSlice";

/**
 * A store with only the slices a component test actually needs, seeded with
 * `preloadedState`. Building it per test keeps state from leaking between them.
 */
export function makeStore(preloadedState = {}) {
  return configureStore({
    reducer: {
      auth: authReducer,
      watchlist: watchlistReducer,
    },
    preloadedState,
  });
}

export function renderWithProviders(
  ui,
  { preloadedState = {}, store = makeStore(preloadedState), route = "/" } = {},
) {
  function Wrapper({ children }) {
    return (
      <Provider store={store}>
        <MemoryRouter initialEntries={[route]}>{children}</MemoryRouter>
      </Provider>
    );
  }

  return { store, ...render(ui, { wrapper: Wrapper }) };
}

export const MOVIE = {
  id: 27205,
  title: "Inception",
  poster_url: "https://image.tmdb.org/t/p/w500/poster.jpg",
  release_date: "2010-07-15",
  rating: 8.4,
};
