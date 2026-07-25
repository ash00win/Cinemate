import axios from "axios";
import MockAdapter from "axios-mock-adapter";
import { beforeEach, describe, expect, it, vi } from "vitest";

import axiosClient, { API_BASE_URL, tokenStorage } from "./axios";

/* The interceptor calls bare `axios.post` for the refresh itself, so the two
   need separate adapters: one for the client, one for the global instance. */
let clientMock;
let globalMock;

beforeEach(() => {
  clientMock = new MockAdapter(axiosClient);
  globalMock = new MockAdapter(axios);
});

describe("tokenStorage", () => {
  it("round-trips access, refresh and user", () => {
    tokenStorage.save({
      access: "a",
      refresh: "r",
      user: { id: 1, username: "ada" },
    });

    expect(tokenStorage.getAccess()).toBe("a");
    expect(tokenStorage.getRefresh()).toBe("r");
    expect(tokenStorage.getUser().username).toBe("ada");
  });

  it("does not erase an existing refresh token when one is not supplied", () => {
    tokenStorage.save({ access: "a", refresh: "r" });
    tokenStorage.save({ access: "a2" });

    expect(tokenStorage.getRefresh()).toBe("r");
  });

  it("returns null instead of throwing on a corrupt user entry", () => {
    localStorage.setItem("user", "{not json");

    expect(tokenStorage.getUser()).toBeNull();
  });

  it("clear() removes every key", () => {
    tokenStorage.save({ access: "a", refresh: "r", user: { id: 1 } });

    tokenStorage.clear();

    expect(tokenStorage.getAccess()).toBeNull();
    expect(tokenStorage.getRefresh()).toBeNull();
    expect(tokenStorage.getUser()).toBeNull();
  });
});

describe("request interceptor", () => {
  it("attaches the access token", async () => {
    tokenStorage.save({ access: "token-123" });

    clientMock.onGet("/watchlist/").reply((config) => {
      expect(config.headers.Authorization).toBe("Bearer token-123");

      return [200, []];
    });

    await axiosClient.get("/watchlist/");
  });

  it("sends no Authorization header when signed out", async () => {
    clientMock.onGet("/movies/trending/").reply((config) => {
      expect(config.headers.Authorization).toBeUndefined();

      return [200, {}];
    });

    await axiosClient.get("/movies/trending/");
  });
});

describe("401 refresh", () => {
  it("refreshes once, then replays the original request", async () => {
    tokenStorage.save({ access: "stale", refresh: "good-refresh" });

    globalMock
      .onPost(`${API_BASE_URL}/auth/token/refresh/`)
      .reply(200, { access: "fresh" });

    clientMock
      .onGet("/watchlist/")
      .replyOnce(401)
      .onGet("/watchlist/")
      .reply(200, [{ id: 1 }]);

    const response = await axiosClient.get("/watchlist/");

    expect(response.status).toBe(200);
    expect(response.data).toEqual([{ id: 1 }]);
    expect(tokenStorage.getAccess()).toBe("fresh");
  });

  it("issues a single refresh for several simultaneous 401s", async () => {
    tokenStorage.save({ access: "stale", refresh: "good-refresh" });

    let refreshCalls = 0;

    globalMock.onPost(`${API_BASE_URL}/auth/token/refresh/`).reply(() => {
      refreshCalls += 1;

      return [200, { access: "fresh" }];
    });

    clientMock
      .onGet("/a/")
      .replyOnce(401)
      .onGet("/b/")
      .replyOnce(401)
      .onGet("/c/")
      .replyOnce(401)
      .onAny()
      .reply(200, {});

    await Promise.all([
      axiosClient.get("/a/"),
      axiosClient.get("/b/"),
      axiosClient.get("/c/"),
    ]);

    expect(refreshCalls).toBe(1);
  });

  it("signs the user out when the refresh token is itself rejected", async () => {
    tokenStorage.save({ access: "stale", refresh: "expired-refresh" });

    globalMock.onPost(`${API_BASE_URL}/auth/token/refresh/`).reply(401);

    clientMock.onGet("/watchlist/").reply(401);

    await expect(axiosClient.get("/watchlist/")).rejects.toThrow();

    expect(tokenStorage.getAccess()).toBeNull();
    expect(window.location.assign).toHaveBeenCalledWith("/login?expired=1");
  });

  it("does not retry when there is no refresh token", async () => {
    let attempts = 0;

    clientMock.onGet("/watchlist/").reply(() => {
      attempts += 1;

      return [401];
    });

    await expect(axiosClient.get("/watchlist/")).rejects.toThrow();

    expect(attempts).toBe(1);
  });

  it("lets a failed login surface its own error instead of refreshing", async () => {
    tokenStorage.save({ refresh: "good-refresh" });

    const refreshSpy = vi.fn(() => [200, { access: "fresh" }]);

    globalMock.onPost(`${API_BASE_URL}/auth/token/refresh/`).reply(refreshSpy);

    clientMock.onPost("/auth/login/").reply(401, { detail: "Invalid" });

    await expect(axiosClient.post("/auth/login/", {})).rejects.toThrow();

    expect(refreshSpy).not.toHaveBeenCalled();
  });

  it("passes through non-401 errors untouched", async () => {
    tokenStorage.save({ access: "a", refresh: "r" });

    clientMock.onGet("/movies/999/").reply(500, { error: "boom" });

    await expect(axiosClient.get("/movies/999/")).rejects.toMatchObject({
      response: { status: 500 },
    });
  });
});
