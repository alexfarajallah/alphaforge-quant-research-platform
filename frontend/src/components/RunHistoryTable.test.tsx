import "@testing-library/jest-dom/vitest";

import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { RunHistoryTable } from "./RunHistoryTable";

describe("RunHistoryTable", () => {
  it("renders an empty state", () => {
    render(
      <MemoryRouter>
        <RunHistoryTable runs={[]} />
      </MemoryRouter>,
    );

    expect(screen.getByText(/no research runs yet/i)).toBeInTheDocument();
  });
});
