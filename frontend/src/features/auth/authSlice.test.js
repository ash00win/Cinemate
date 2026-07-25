import { describe, expect, it } from "vitest";

import { tokenStorage } from "../../api/axios";
import authReducer, { login, logout } from "./authSlice";

const INITIAL = {
  token: null,
  user: null,
  isAuthenticated: false,
  loading: false,
  successMessage: null,
  error: null,
};

const LOGIN_RESPONSE = {
  access: "access-token",
  refresh: "refresh-token",
  user: { id: 1, username: "ada", email: "ada@example.com" },
};

describe("authSlice", () => {
  it("persists both tokens on a successful login", () => {
    const state = authReducer(INITIAL, {
      type: login.fulfilled.type,
      payload: LOGIN_RESPONSE,
    });

    expect(state.isAuthenticated).toBe(true);
    expect(state.token).toBe("access-token");
    expect(state.user.username).toBe("ada");

    // Without the refresh token the session silently dies after an hour.
    expect(tokenStorage.getRefresh()).toBe("refresh-token");
  });

  it("clears every stored key on logout", () => {
    tokenStorage.save(LOGIN_RESPONSE);

    const state = authReducer(
      { ...INITIAL, token: "access-token", isAuthenticated: true },
      logout(),
    );

    expect(state.isAuthenticated).toBe(false);
    expect(state.token).toBeNull();
    expect(tokenStorage.getAccess()).toBeNull();
    expect(tokenStorage.getRefresh()).toBeNull();
    expect(tokenStorage.getUser()).toBeNull();
  });

  it("records the rejection payload on a failed login", () => {
    const state = authReducer(
      { ...INITIAL, loading: true },
      {
        type: login.rejected.type,
        payload: { detail: "Invalid credentials." },
      },
    );

    expect(state.loading).toBe(false);
    expect(state.error).toEqual({ detail: "Invalid credentials." });
    expect(state.isAuthenticated).toBe(false);
  });

  it("clears a previous error when a new login starts", () => {
    const state = authReducer(
      { ...INITIAL, error: { detail: "old" } },
      { type: login.pending.type },
    );

    expect(state.loading).toBe(true);
    expect(state.error).toBeNull();
  });
});
