/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        display: ['"Archivo Black"', '"Space Grotesk"', 'sans-serif'],
        sans: ['"Space Grotesk"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      colors: {
        paper: {
          50: '#FFFDF7',
          100: '#F4EFE1',
          200: '#E8DFC8',
          300: '#D6C9A9',
        },
        ink: {
          900: '#16161B',
          700: '#353542',
          500: '#646475',
        },
        riso: {
          coral: '#F04E3E',
          cobalt: '#1E5CE6',
          mustard: '#F4C427',
          teal: '#149B7A',
          overprint: '#2A1F5E',
        },
      },
      boxShadow: {
        riso: '4px 4px 0px #16161B',
        'riso-sm': '2px 2px 0px #16161B',
        'riso-lg': '6px 6px 0px #16161B',
        'riso-coral': '4px 4px 0px #F04E3E',
        'riso-cobalt': '4px 4px 0px #1E5CE6',
      },
    },
  },
  plugins: [],
};
