/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50:  "#eef4ff",
          100: "#dce8ff",
          200: "#b3cdff",
          300: "#80acff",
          400: "#4d82ff",
          500: "#2563eb",
          600: "#1d4fc4",
          700: "#173e9b",
          800: "#142f72",
          900: "#0f1f4d",
        },
        violet: { 500: "#7c3aed" },
      },
      fontFamily: {
        display: ["Poppins", "sans-serif"],
        body:    ["Poppins", "sans-serif"],
      },
      borderRadius: {
        glass: "20px",
      },
      backdropBlur: {
        glass: "16px",
      },
      boxShadow: {
        glass: "0 8px 32px 0 rgba(31,38,135,0.15)",
      },
      backgroundImage: {
        "app-gradient":
          "linear-gradient(135deg,#eef4ff 0%,#f8fafc 40%,#f3e8ff 100%)",
        "app-gradient-dark":
          "linear-gradient(135deg,#0b1020 0%,#0f1530 50%,#1a1240 100%)",
      },
      keyframes: {
        "float-up": {
          "0%,100%": { transform: "translateY(0px)"  },
          "50%":     { transform: "translateY(-16px)" },
        },
        "float-down": {
          "0%,100%": { transform: "translateY(0px)"  },
          "50%":     { transform: "translateY(12px)"  },
        },
        "slide-up": {
          "0%":   { transform: "translateY(100%)", opacity: "0" },
          "100%": { transform: "translateY(0)",    opacity: "1" },
        },
      },
      animation: {
        "float-up":   "float-up   7s ease-in-out infinite",
        "float-down": "float-down 9s ease-in-out infinite",
        "slide-up":   "slide-up 0.25s cubic-bezier(0.22,1,0.36,1)",
      },
    },
  },
  plugins: [],
};