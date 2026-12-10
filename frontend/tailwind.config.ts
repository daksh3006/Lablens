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
          50: "#ECFEFF",
          100: "#CFFAFE",
          200: "#99F6E4",
          500: "#0D9488",
          600: "#0F766E",
          700: "#115E59",
        },
        brand: {
          teal: "#0E9AA7",
          blue: "#2563EB",
          navy: "#0D2440",
        },
      },
      boxShadow: {
        soft: "0 16px 44px -14px rgba(13, 36, 64, 0.12)",
        card: "0 6px 26px -6px rgba(13, 148, 136, 0.10)",
      },
    },
  },
  plugins: [],
};

export default config;
