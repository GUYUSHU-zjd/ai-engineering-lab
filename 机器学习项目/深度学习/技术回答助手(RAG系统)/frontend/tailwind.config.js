/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        bg: { primary: "#1a1a2e", secondary: "#16213e", card: "#0f3460" },
        accent: { primary: "#533483", hover: "#6c4e99", light: "#e8b227" },
        text: { primary: "#e0e0e0", secondary: "#a0a0b0" },
      },
    },
  },
  plugins: [require("@tailwindcss/typography")],
};
