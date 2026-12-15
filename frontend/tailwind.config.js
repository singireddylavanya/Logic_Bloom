/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        lb: {
          deep: '#3B0764',
          primary: '#6D28D9',
          pink: '#D946EF',
          bg: '#FAF5FF',
          card: '#FFFFFF',
          softPurple: '#EDE9FE',
          softPink: '#FCE7F3',
          text: '#1F1235',
          muted: '#756681',
          border: '#E9D5FF',
          success: '#15803D',
          error: '#DC2626',
          editor: '#18181B',
        },
      },
      fontFamily: {
        sans: ['Inter', 'Plus Jakarta Sans', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'Consolas', 'monospace'],
      },
      boxShadow: {
        card: '0 4px 20px -2px rgba(109, 40, 217, 0.07), 0 2px 6px -1px rgba(59, 7, 100, 0.04)',
        soft: '0 2px 10px -2px rgba(109, 40, 217, 0.08)',
        glow: '0 6px 20px -4px rgba(109, 40, 217, 0.35)',
      },
    },
  },
  plugins: [],
}
