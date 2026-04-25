import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        ghost: {
          50: "#f0f0ff",
          100: "#e0e0fe",
          500: "#6366f1",
          600: "#4f46e5",
          900: "#1e1b4b",
        },
        mist: "#c4c4d4",
      },
      fontFamily: {
        sans: ["var(--font-inter)", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;
