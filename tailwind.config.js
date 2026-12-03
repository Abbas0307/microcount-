/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Phase 27: Premium Scientific Laboratory Design Tokens
        lab: {
          bg: '#F5F6F2',
          surface: '#FFFFFF',
          secondary: '#EEF1EC',
          text: '#18211F',
          muted: '#78827D',
          border: '#E5E9E4',
          emerald: '#167D63',
          'emerald-light': '#E8F5F1',
          blue: '#4779B8',
          'blue-light': '#EDF4FC',
          warning: '#D69A36',
          error: '#C94B4B',
          success: '#27845F',
        },
        // Semantic aliases
        main: '#F5F6F2',
        workspace: '#FFFFFF',
        surface: {
          DEFAULT: '#FFFFFF',
          subtle: '#EEF1EC',
        },
        emerald: {
          DEFAULT: '#167D63',
          light: '#E8F5F1',
          border: '#A3D9C9',
          dark: '#11614D',
        },
        scientific: {
          blue: '#4779B8',
          'blue-light': '#EDF4FC',
        },
        // Compatibility fallbacks
        ink: {
          950: '#18211F',
          900: '#232D2B',
          800: '#34403D',
          700: '#4D5B57',
          600: '#78827D',
          500: '#9BA39F',
        },
        lime: {
          DEFAULT: '#167D63',
          light: '#E8F5F1',
          dim: 'rgba(22, 125, 99, 0.08)',
          glow: 'rgba(22, 125, 99, 0.15)',
        },
        cobalt: {
          DEFAULT: '#4779B8',
          light: '#EDF4FC',
          dim: 'rgba(71, 121, 184, 0.10)',
          glow: 'rgba(71, 121, 184, 0.20)',
        },
        pearl: '#18211F',
        muted: '#78827D',
      },
      fontFamily: {
        heading: ['"Manrope"', '"Sora"', 'sans-serif'],
        sans: ['"Inter"', '"Manrope"', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'monospace'],
      },
      letterSpacing: {
        tightest: '-0.04em',
        tighter:  '-0.02em',
        wide:     '0.06em',
        wider:    '0.10em',
      },
      boxShadow: {
        lab: '0 2px 8px rgba(25, 45, 35, 0.04), 0 1px 2px rgba(25, 45, 35, 0.02)',
        'lab-elevated': '0 8px 24px rgba(25, 45, 35, 0.06), 0 2px 6px rgba(25, 45, 35, 0.03)',
      },
      transitionTimingFunction: {
        'expo-out': 'cubic-bezier(0.16, 1, 0.3, 1)',
        'expo-in':  'cubic-bezier(0.7, 0, 0.84, 0)',
      },
    },
  },
  plugins: [],
}
