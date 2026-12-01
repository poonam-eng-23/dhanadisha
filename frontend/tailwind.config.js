/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        forest: "#145A43",
        primary: "#218C68",
        mint: "#E9F5EF",
        cream: "#FFF9EF",
        navy: "#19324D",
        lightgrey: "#F4F6F5",
        warning: "#E9A23B",
      },
      fontFamily: {
        sans: ["'Inter'", "'Noto Sans Kannada'", "'Noto Sans Devanagari'", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
