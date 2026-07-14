/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        firmiq: {
          bg: '#F5F2EA',          // Warmer Ivory background
          surface: '#FCFBF9',     // Paper-like white for cards/surfaces
          sidebar: '#F1EDE1',     // Slightly darker ivory for structure
          accent: '#8A3324',      // Red-thread maroon
          'accent-hover': '#991B1B', // Lighter Burgundy
          success: '#059669',     // Emerald 600
          warning: '#D97706',     // Amber 600
          danger: '#DC2626',      // Red 600
          muted: '#9CA3AF',       // Gray 400
          border: '#E5E7EB',      // Gray 200
          'text-primary': '#111827', // Gray 900
          'text-secondary': '#4B5563', // Gray 600
          card: '#FFFFFF',
          'card-hover': '#F9FAFB', // Gray 50
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        serif: ['"Merriweather"', 'serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'slide-up': 'slideUp 0.3s ease-out',
        'slide-in': 'slideIn 0.3s ease-out',
        'fade-in': 'fadeIn 0.3s ease-out',
        'glow': 'glow 2s ease-in-out infinite alternate',
      },
      keyframes: {
        slideUp: {
          '0%': { transform: 'translateY(10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        slideIn: {
          '0%': { transform: 'translateX(-10px)', opacity: '0' },
          '100%': { transform: 'translateX(0)', opacity: '1' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        glow: {
          '0%': { boxShadow: '0 0 5px rgba(201, 168, 76, 0.2)' },
          '100%': { boxShadow: '0 0 20px rgba(201, 168, 76, 0.4)' },
        },
      },
    },
  },
  plugins: [
    require('@tailwindcss/typography'),
  ],
};
