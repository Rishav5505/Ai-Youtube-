/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './app/**/*.{js,ts,jsx,tsx}',
    './pages/**/*.{js,ts,jsx,tsx}',
    './components/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        // ToonNova dark theme
        'brand-dark': '#0a0e27',
        'brand-darker': '#050812',
        'brand-purple': '#a855f7',
        'brand-cyan': '#06b6d4',
        'brand-accent': '#ec4899',
      },
      backgroundImage: {
        'gradient-brand': 'linear-gradient(135deg, #a855f7 0%, #06b6d4 100%)',
      },
    },
  },
  plugins: [],
  safelist: [
    'dark',
  ],
}
