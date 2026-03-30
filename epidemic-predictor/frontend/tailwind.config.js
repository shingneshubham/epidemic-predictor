/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: '#f8fafc',
        surface: '#ffffff',
        surfaceHigh: '#f1f5f9',
        primary: '#0ea5e9',
        secondary: '#6366f1',
        tertiary: '#f43f5e',
        outline: '#e2e8f0',
        textMain: '#0f172a',
        textMuted: '#64748b'
      },
      fontFamily: {
        outfit: ['Outfit', 'sans-serif'],
        grotesk: ['Space Grotesk', 'sans-serif'],
        manrope: ['Manrope', 'sans-serif']
      }
    },
  },
  plugins: [],
}
