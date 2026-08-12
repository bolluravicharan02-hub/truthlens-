/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#0b1220",
          900: "#122033",
          800: "#1b2d45",
          700: "#2a4060",
          500: "#5b6b82",
          400: "#8490a3",
        },
        paper: {
          50: "#fbf8f3",
          100: "#f4efe6",
          200: "#e8dfd0",
        },
        teal: {
          50: "#e8f7f4",
          100: "#c7ebe4",
          500: "#0f8f82",
          600: "#0b7369",
          700: "#0a5c54",
        },
        amber: {
          500: "#c9862a",
          600: "#a86b18",
        },
        rose: {
          500: "#b42318",
          600: "#912018",
        },
      },
      fontFamily: {
        display: ["Fraunces", "Georgia", "serif"],
        sans: ["Outfit", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(18,32,51,0.04), 0 12px 32px -16px rgba(18,32,51,0.18)",
        lift: "0 20px 50px -24px rgba(18,32,51,0.28)",
      },
    },
  },
  plugins: [],
};
