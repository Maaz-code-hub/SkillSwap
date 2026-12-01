/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', '"Noto Sans Kannada"', '"Noto Sans Devanagari"', 'system-ui', 'sans-serif'],
        display: ['"Space Grotesk"', '"Plus Jakarta Sans"', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        street: '4px 4px 0px #0F172A',
        'street-sm': '2px 2px 0px #0F172A',
        'street-lg': '6px 6px 0px #0F172A',
      },
    },
  },
  plugins: [],
};
