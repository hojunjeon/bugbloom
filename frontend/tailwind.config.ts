import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        terminal: {
          bg: '#0a0a0f',
          'bg-secondary': '#111827',
          'bg-tertiary': '#1f2937',
          border: '#374151',
          'border-light': '#4b5563',
          green: '#00c853',
          red: '#ff1744',
          blue: '#3b82f6',
          yellow: '#ffc107',
          orange: '#ff9800',
          text: '#e5e7eb',
          'text-muted': '#9ca3af',
          'text-dim': '#6b7280',
        },
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'Fira Code', 'Consolas', 'monospace'],
        sans: ['Inter', 'Noto Sans KR', 'sans-serif'],
      },
      fontSize: {
        'xxs': '0.65rem',
      },
    },
  },
  plugins: [],
};

export default config;
