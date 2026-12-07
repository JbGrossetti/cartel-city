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
          50: '#FAF6EE',
          100: '#EFE7D8',
          200: '#DFD1B8',
          300: '#C7B293',
        },
        ink: {
          900: '#1E1715',
          700: '#423531',
          500: '#75655E',
        },
        riso: {
          coral: '#8E1E29',      // Barragán Oxblood Crimson (Banks / Weapons)
          cobalt: '#324A54',     // Deep Mineral Slate (Plaza Central / Casinos)
          pink: '#E2528F',       // Iconic Bougainvillea Pink (Plaza Accent / Drugs)
          mustard: '#E9A63B',    // Sunburst Apricot (Haciendas / Gold)
          teal: '#4E9AA8',       // Azul Pool (Team / Build / Harbor)
          overprint: '#5C1119',  // Deep Wine Shadow
        },
      },
      boxShadow: {
        riso: '4px 4px 0px #1E1715',
        'riso-sm': '2px 2px 0px #1E1715',
        'riso-lg': '6px 6px 0px #1E1715',
        'riso-coral': '4px 4px 0px #8E1E29',
        'riso-cobalt': '4px 4px 0px #E2528F',
      },
    },
  },
  plugins: [],
};
