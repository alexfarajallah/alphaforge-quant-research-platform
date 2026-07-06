import "@testing-library/jest-dom/vitest";

import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ResearchRunForm } from "./ResearchRunForm";

const factors = [
  {
    name: "momentum_20",
    lookback: 20,
    description: "20-day adjusted-close momentum",
  },
];

describe("ResearchRunForm", () => {
  afterEach(() => {
    cleanup();
  });

  it("renders the research form", () => {
    render(<ResearchRunForm availableFactors={factors} isSubmitting={false} onSubmit={vi.fn()} />);

    expect(screen.getByRole("button", { name: /run research backtest/i })).toBeInTheDocument();
    expect(screen.getByLabelText(/start date/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/starting capital/i)).toBeInTheDocument();
  });

  it("validates bad top_n and invalid capital", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    render(
      <ResearchRunForm availableFactors={factors} isSubmitting={false} onSubmit={onSubmit} />,
    );

    const topNInput = screen.getAllByLabelText(/top n/i)[0];
    const capitalInput = screen.getAllByLabelText(/starting capital/i)[0];

    await user.clear(topNInput);
    await user.type(topNInput, "0");
    await user.clear(capitalInput);
    await user.type(capitalInput, "0");
    await user.click(screen.getByRole("button", { name: /run research backtest/i }));

    expect(screen.getByText(/top_n must be at least 1/i)).toBeInTheDocument();
    expect(screen.getByText(/starting capital must be greater than 0/i)).toBeInTheDocument();
    expect(onSubmit).not.toHaveBeenCalled();
  });
});
