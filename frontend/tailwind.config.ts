import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-sans)", "system-ui", "sans-serif"],
        serif: ["var(--font-serif)", "Georgia", "serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      colors: {
        canvas: "var(--ll-canvas)",
        surface: "var(--ll-surface)",
        ink: "var(--ll-ink)",
        muted: "var(--ll-muted)",
        sage: {
          50: "#F2F7F4",
          100: "#E1EDE6",
          200: "#C4DCD0",
          500: "#2C7A62",
          600: "#1F5F4B",
          700: "#174839",
        },
      },
      boxShadow: {
        soft: "0 12px 40px -12px rgba(17, 34, 30, 0.08)",
        card: "0 4px 24px -6px rgba(17, 34, 30, 0.06)",
      },
    },
  },
  plugins: [],
};

export default config;
