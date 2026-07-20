/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./src/**/*.{html,ts}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        midnight: {
          900: '#0a0e27',
          800: '#0f1536',
          700: '#1a1f4a',
          600: '#252b5e',
          500: '#303776',
          400: '#3b438e',
          300: '#464fa6',
          200: '#515bbe',
          100: '#5c67d6',
          50: '#6773ee',
        },
      },
      backgroundImage: {
        'midnight-gradient': 'linear-gradient(135deg, #0a0e27 0%, #1a1f4a 50%, #252b5e 100%)',
        'midnight-gradient-light': 'linear-gradient(135deg, #1a1f4a 0%, #252b5e 50%, #303776 100%)',
      },
    },
  },
  plugins: [require('daisyui')],
  daisyui: {
    themes: [
      {
        midnight: {
          "primary": "#6773ee",
          "secondary": "#464fa6",
          "accent": "#5c67d6",
          "neutral": "#1a1f4a",
          "base-100": "#0a0e27",
          "base-200": "#1a1f4a",
          "base-300": "#252b5e",
          "base-content": "#e8eaf6",
          "info": "#515bbe",
          "success": "#4ade80",
          "warning": "#fbbf24",
          "error": "#f87171",
        },
      },
      'light',
      'dark',
    ],
  },
};
