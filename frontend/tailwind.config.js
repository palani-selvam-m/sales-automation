/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#161B2E",
        paper: "#FAF7F0",
        dial: { DEFAULT: "#2F5D8A", light: "#3E74A8" },
        signal: {
          strong: "#1B8A5A",
          mid: "#C97A2B",
          flat: "#9AA3B2",
        },
      },
      fontFamily: {
        display: ["Space Grotesk", "sans-serif"],
        sans: ["IBM Plex Sans", "sans-serif"],
        mono: ["IBM Plex Mono", "monospace"],
      },
    },
  },
  plugins: [],
};
