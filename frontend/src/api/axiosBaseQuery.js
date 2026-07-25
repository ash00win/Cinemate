import axiosClient from "./axios";

/**
 * RTK Query on top of the existing axios client.
 *
 * Deliberately not fetchBaseQuery: that would issue its own requests and skip
 * the interceptors in axios.js, so an expired access token would surface as a
 * bare 401 instead of being refreshed and retried.
 */
export const axiosBaseQuery =
  () =>
  async ({ url, method = "GET", data, params }) => {
    try {
      const result = await axiosClient({ url, method, data, params });

      return { data: result.data };
    } catch (axiosError) {
      return {
        error: {
          status: axiosError.response?.status,
          data: axiosError.response?.data ?? axiosError.message,
        },
      };
    }
  };

/** Turns an RTK Query error into a sentence worth showing a person. */
export function describeQueryError(error, fallback = "Something went wrong.") {
  if (!error) return null;

  const body = error.data;

  if (typeof body === "string") return body;

  if (body?.error) return body.error;

  if (body?.detail) return body.detail;

  if (error.status === 429) {
    return "Too many requests. Please wait a moment and try again.";
  }

  return fallback;
}
