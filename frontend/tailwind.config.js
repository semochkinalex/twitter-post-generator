/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["DM Sans", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      colors: {
        surface: {
          900: "#0c0e12",
          800: "#12151c",
          700: "#1a1e28",
          600: "#232834",
        },
        accent: {
          DEFAULT: "#5b8cff",
          dim: "#3d5a9e",
        },
        mint: "#3ecf8e",
        coral: "#ff6b6b",
      },
      boxShadow: {
        card: "0 4px 24px -4px rgba(0,0,0,0.45), 0 0 0 1px rgba(255,255,255,0.04)",
      },
    },
  },
  plugins: [],
};
