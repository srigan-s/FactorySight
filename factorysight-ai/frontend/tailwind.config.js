/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        factory: {
          ink: "#101827",
          navy: "#17345f",
          blue: "#1c4f8f",
          panel: "#f7f8fa",
          line: "#d7dde5",
          steel: "#4b5563",
          cyan: "#0891b2",
        },
      },
      boxShadow: {
        panel: "0 10px 30px rgba(17, 24, 39, 0.08)",
      },
    },
  },
  plugins: [],
};
