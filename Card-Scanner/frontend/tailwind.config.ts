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
        sans: ["Inter Variable", "system-ui", "sans-serif"],
        display: ["Bricolage Grotesque Variable", "system-ui", "sans-serif"],
      },
      colors: {
        primary: {
          50: "#edf7f5",
          100: "#d3ece7",
          200: "#a8d9d0",
          300: "#74bfb3",
          400: "#439f94",
          500: "#27847a",
          600: "#156a62",
          700: "#11564f",
          800: "#0f4540",
          900: "#0e3936",
          950: "#072321",
        },
        accent: {
          300: "#ffd56b",
          400: "#f7bc2f",
          500: "#e3a40f",
        },
        // Neutrals with a slight green cast to sit with the primary.
        gray: {
          50: "#f4f6f5",
          100: "#eaeeed",
          200: "#dce2e0",
          300: "#c3ccca",
          400: "#8e9a98",
          500: "#66726f",
          600: "#4a5553",
          700: "#353f3d",
          800: "#212a29",
          900: "#111918",
        },
      },
      keyframes: {
        scan: {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(11rem)" },
        },
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(24px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "fade-in": {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        float: {
          "0%, 100%": { transform: "translateY(0) rotate(-1deg)" },
          "50%": { transform: "translateY(-10px) rotate(1deg)" },
        },
        "soft-pulse": {
          "0%, 100%": { opacity: "0.55", transform: "scale(1)" },
          "50%": { opacity: "0.9", transform: "scale(1.08)" },
        },
        "scan-product": {
          "0%, 100%": { transform: "translateY(-8px)", opacity: "0.6" },
          "50%": { transform: "translateY(145px)", opacity: "1" },
        },
      },
      animation: {
        scan: "scan 3.6s ease-in-out infinite",
        "fade-up": "fade-up 700ms ease-out both",
        "fade-in": "fade-in 800ms ease-out both",
        float: "float 5s ease-in-out infinite",
        "soft-pulse": "soft-pulse 4s ease-in-out infinite",
        "scan-product": "scan-product 3s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};

export default config;
