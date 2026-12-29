/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        italia: {
          blue: 'rgb(var(--brand-primary) / <alpha-value>)',
          dark: 'rgb(var(--brand-primary-dark) / <alpha-value>)',
          darker: '#002B55',
          light: '#e6f0ff',
          muted: '#5a6772'
        },
        brand: {
          accent: 'rgb(var(--brand-accent) / <alpha-value>)',
          secondary: 'rgb(var(--brand-accent-secondary) / <alpha-value>)'
        },
        pa: {
          bg: '#f8fafc',
          card: '#ffffff',
          border: '#d9e2ec',
          text: '#1a202c',
          muted: '#627d98'
        }
      },
      fontFamily: {
        sans: ['Titillium Web', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
