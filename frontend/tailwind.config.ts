import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#172033",
        muted: "#5d6b82",
        panel: "#f7f9fc",
        line: "#d8e0eb",
        accent: "#2563eb",
      },
      boxShadow: {
        subtle: "0 1px 2px rgba(16, 24, 40, 0.06)",
      },
    },
  },
  plugins: [],
} satisfies Config;
