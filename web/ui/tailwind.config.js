/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        eats: {
          red: '#c8102e',
          'red-dark': '#a30c24',
          'red-light': '#fcf1f2',
          black: '#121212',
          charcoal: '#222222',
          ink: '#333333',
          muted: '#666666',
          sand: '#fbfaf8',
          parchment: '#f4f2ee',
          border: '#e6e4df',
          'border-dark': '#d3d0c9',
        },
      },
      fontFamily: {
        serif: ['Georgia', 'Cambria', '"Times New Roman"', 'Times', 'serif'],
        sans: ['-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'Roboto', 'Helvetica', 'Arial', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
