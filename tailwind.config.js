/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        logo: ['"Cartel City Deco"', '"Cartel City Razor"', 'sans-serif'],
        display: ['"Cartel City Razor"', '"Space Grotesk"', 'sans-serif'],
        sans: ['"Space Grotesk"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      colors: {
        noir: {
          950: '#070B14',
          900: '#0C1220',
          850: '#111A2E',
          800: '#16213A',
          700: '#1F2F52',
          600: '#2E4370',
        },
        amberlamp: {
          300: '#FCD34D',
          400: '#FBBF24',
          500: '#F59E0B',
          600: '#D97706',
        },
        cartel: {
          crimson: '#E11D48',
          emerald: '#10B981',
          sky: '#38BDF8',
          gold: '#F59E0B',
        },
      },
      boxShadow: {
        card: '0 10px 28px -8px rgba(0, 0, 0, 0.72), 0 1px 0 rgba(255, 255, 255, 0.06) inset',
        lamp: '0 0 24px rgba(245, 158, 11, 0.25)',
      },
    },
  },
  plugins: [],
};
