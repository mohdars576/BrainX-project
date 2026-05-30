export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        'brand-dark': '#0a0e27',
        'brand-darker': '#0f1424',
        'brand-accent': '#3b82f6',
        'brand-accent-light': '#60a5fa',
      },
      backgroundColor: {
        'primary': '#0a0e27',
        'secondary': '#1a1f3a',
      },
    },
  },
  plugins: [],
}
