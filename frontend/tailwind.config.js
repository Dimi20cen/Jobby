/** @type {import('tailwindcss').Config} */
export default {
  content: [
    './index.html',
    './src/**/*.{vue,ts}',
  ],
  theme: {
    extend: {
      colors: {
        bg: '#F7F8F0',
        surface: '#FFFFFF',
        border: '#E2E5DC',
        text: '#355872',
        'text-dim': '#7A8A99',
        accent: '#7AAACE',
        'accent-soft': '#9CD5FF',
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
