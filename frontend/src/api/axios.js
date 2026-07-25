import axios from "axios";

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1";

const axiosClient = axios.create({
  baseURL: API_BASE_URL,
});

/* TOKEN STORAGE
   Kept in one place so the interceptor below and the auth slice can never
   disagree about which key holds what. */

export const tokenStorage = {
  getAccess: () => localStorage.getItem("token"),
  getRefresh: () => localStorage.getItem("refreshToken"),

  getUser: () => {
    const raw = localStorage.getItem("user");

    if (!raw) return null;

    try {
      return JSON.parse(raw);
    } catch {
      // A corrupt entry should log the user out, not crash the app at boot.
      localStorage.removeItem("user");

      return null;
    }
  },

  save: ({ access, refresh, user }) => {
    if (access) localStorage.setItem("token", access);
    if (refresh) localStorage.setItem("refreshToken", refresh);
    if (user) localStorage.setItem("user", JSON.stringify(user));
  },

  clear: () => {
    localStorage.removeItem("token");
    localStorage.removeItem("refreshToken");
    localStorage.removeItem("user");
  },
};

axiosClient.interceptors.request.use((config) => {
  const token = tokenStorage.getAccess();

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

/* REFRESH ON 401

   The access token lives for an hour. Without this the app keeps a stale token
   in localStorage, so ProtectedRoute still believes the user is signed in while
   every request fails. On a 401 we trade the refresh token for a new access
   token once, replay the original request, and only sign the user out if the
   refresh itself is rejected.

   Concurrent 401s share a single refresh call — otherwise a page that fires
   four requests at once would fire four refreshes. */

let refreshPromise = null;

const onSessionExpired = () => {
  tokenStorage.clear();

  // A full navigation is deliberate: it drops in-memory Redux state, so no
  // stale authenticated data survives into the logged-out view.
  if (window.location.pathname !== "/login") {
    window.location.assign("/login?expired=1");
  }
};

const requestNewAccessToken = async () => {
  const refresh = tokenStorage.getRefresh();

  if (!refresh) return null;

  try {
    // A bare axios call, not axiosClient: the refresh endpoint must not be
    // caught by this same interceptor when it 401s.
    const { data } = await axios.post(`${API_BASE_URL}/auth/token/refresh/`, {
      refresh,
    });

    tokenStorage.save({ access: data.access, refresh: data.refresh });

    return data.access;
  } catch {
    return null;
  }
};

axiosClient.interceptors.response.use(
  (response) => response,

  async (error) => {
    const original = error.config;

    // Login and register legitimately return 401/400 for bad credentials.
    // Retrying those would mask the real error from the user.
    const isAuthEndpoint = original?.url?.includes("/auth/");

    if (
      error.response?.status !== 401 ||
      original?._retried ||
      isAuthEndpoint ||
      !tokenStorage.getRefresh()
    ) {
      return Promise.reject(error);
    }

    original._retried = true;

    refreshPromise = refreshPromise ?? requestNewAccessToken();

    const newAccess = await refreshPromise;

    refreshPromise = null;

    if (!newAccess) {
      onSessionExpired();

      return Promise.reject(error);
    }

    original.headers.Authorization = `Bearer ${newAccess}`;

    return axiosClient(original);
  },
);

export default axiosClient;
