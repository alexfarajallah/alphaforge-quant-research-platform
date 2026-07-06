import "@testing-library/jest-dom/vitest";

import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { MetricCard } from "./MetricCard";

describe("MetricCard", () => {
  it("formats percentage and money values", () => {
    const { rerender } = render(
      <MetricCard label="Total Return" value={0.1234} format="percent" />,
    );

    expect(screen.getByText("12.34%")).toBeInTheDocument();

    rerender(<MetricCard label="Final NAV" value={123456.78} format="money" />);

    expect(screen.getByText("$123,457")).toBeInTheDocument();
  });
});
