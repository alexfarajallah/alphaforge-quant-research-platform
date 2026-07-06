import "@testing-library/jest-dom/vitest";

import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { ErrorState } from "./ErrorState";

describe("ErrorState", () => {
  it("renders an API error message", () => {
    render(<ErrorState message="Backend is unreachable" />);

    expect(screen.getByText(/something went wrong/i)).toBeInTheDocument();
    expect(screen.getByText(/backend is unreachable/i)).toBeInTheDocument();
  });
});
