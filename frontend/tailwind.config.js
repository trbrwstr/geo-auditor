/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        geo: {
          dark: '#0f3460',
          darker: '#16213e',
          accent: '#e94560',
          surface: '#f4f6f8',
        }
      }
    },
  },
  plugins: [],
}
