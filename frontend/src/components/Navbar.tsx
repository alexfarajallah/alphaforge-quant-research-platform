import { Link } from "react-router-dom";

import { apiBaseUrl } from "../api/client";

export function Navbar() {
  return (
    <header className="border-b border-line bg-white">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        <Link to="/" className="flex flex-col">
          <span className="text-lg font-semibold tracking-tight text-ink">AlphaForge</span>
          <span className="text-xs text-muted">Quant Research Dashboard</span>
        </Link>
        <div className="text-right text-xs text-muted">
          <div>Backend</div>
          <div className="font-medium text-ink">{apiBaseUrl()}</div>
        </div>
      </div>
    </header>
  );
}
