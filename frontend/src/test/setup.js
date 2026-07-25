import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, beforeEach, vi } from "vitest";

afterEach(() => {
  cleanup();

  localStorage.clear();

  vi.restoreAllMocks();
});

beforeEach(() => {
  localStorage.clear();
});

// jsdom refuses to navigate and logs a "Not implemented" error. The refresh
// interceptor calls window.location.assign on an expired session, so tests
// replace it with a spy they can assert on.
beforeEach(() => {
  delete window.location;

  window.location = {
    pathname: "/",
    assign: vi.fn(),
    href: "http://localhost/",
  };
});
