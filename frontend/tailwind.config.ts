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
          50: "#ECFDF5",
          100: "#D1FAE5",
          200: "#A7F3D0",
          500: "#10B981",
          600: "#059669",
          700: "#047857",
        },
        brand: {
          teal: "#10B981",
          blue: "#94A3B8",
          navy: "#050911",
        },
      },
      boxShadow: {
        soft: "0 20px 50px -12px rgba(0, 0, 0, 0.45)",
        card: "0 10px 30px -8px rgba(0, 0, 0, 0.25)",
      },
    },
  },
  plugins: [],
};

export default config;
