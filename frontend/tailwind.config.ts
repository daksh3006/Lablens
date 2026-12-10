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
          50: "#EEF2FF",
          100: "#E0E7FF",
          200: "#C7D2FE",
          500: "#4F46E5",
          600: "#4338CA",
          700: "#3730A3",
        },
        brand: {
          teal: "#0891B2",
          blue: "#4F46E5",
          navy: "#0F172A",
        },
      },
      boxShadow: {
        soft: "0 18px 46px -14px rgba(55, 48, 163, 0.16)",
        card: "0 8px 28px -6px rgba(79, 70, 229, 0.11)",
      },
    },
  },
  plugins: [],
};

export default config;
