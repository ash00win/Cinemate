import { describe, expect, it } from "vitest";

import { describeQueryError } from "./axiosBaseQuery";

describe("describeQueryError", () => {
  it("returns null when nothing went wrong", () => {
    expect(describeQueryError(null)).toBeNull();
  });

  it("uses the API's own error message", () => {
    expect(
      describeQueryError({
        status: 502,
        data: { error: "The movie database is currently unavailable." },
      }),
    ).toBe("The movie database is currently unavailable.");
  });

  it("uses DRF's detail field", () => {
    expect(
      describeQueryError({ status: 404, data: { detail: "Not found." } }),
    ).toBe("Not found.");
  });

  it("explains a rate limit in plain words", () => {
    expect(describeQueryError({ status: 429, data: {} })).toMatch(
      /Too many requests/,
    );
  });

  it("passes a plain string body straight through", () => {
    expect(describeQueryError({ status: 500, data: "Network Error" })).toBe(
      "Network Error",
    );
  });

  it("falls back rather than showing a serialised object", () => {
    const message = describeQueryError({
      status: 500,
      data: { username: ["already taken"] },
    });

    expect(message).toBe("Something went wrong.");
    expect(message).not.toContain("{");
  });
});
