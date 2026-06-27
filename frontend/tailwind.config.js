/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        paper: '#FAF7F0',
        'paper-dim': '#F2EDE1',
        ink: '#1B2430',
        'ink-soft': '#3D4759',
        route: '#FF6B35',
        'route-dark': '#E0531F',
        sage: '#7C9885',
        'sage-dim': '#E4ECE6',
        hairline: '#E8E2D4',
        amber: '#E0A526',
      },
      fontFamily: {
        display: ['"Space Grotesk"', 'sans-serif'],
        body: ['"Inter"', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      borderRadius: {
        none: '0px',
        sm: '2px',
        DEFAULT: '4px',
        md: '6px',
        lg: '10px',
      },
      boxShadow: {
        card: '0 1px 2px rgba(27, 36, 48, 0.04), 0 1px 1px rgba(27, 36, 48, 0.03)',
      },
    },
  },
  plugins: [],
}
