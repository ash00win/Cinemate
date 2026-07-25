import { configureStore } from "@reduxjs/toolkit";

import { comparisonsApi } from "../api/comparisonsApi";
import { moviesApi } from "../api/moviesApi";
import authReducer from "../features/auth/authSlice";
import watchlistReducer from "../features/watchlist/watchlistSlice";

export const store = configureStore({
  reducer: {
    auth: authReducer,
    watchlist: watchlistReducer,
    [moviesApi.reducerPath]: moviesApi.reducer,
    [comparisonsApi.reducerPath]: comparisonsApi.reducer,
  },

  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware().concat(
      moviesApi.middleware,
      comparisonsApi.middleware,
    ),
});
