import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Vite config to enable React + JSX.
export default defineConfig({
  // Important: include .js so JSX inside App.js/components/*.js is transformed.
  plugins: [react({ include: '**/*.{js,jsx}' })],
  // Allow writing JSX inside .js files (beginner-friendly requirement: App.js, etc.)
  // Vite already handles .jsx, but .js needs an explicit loader override.
  esbuild: {
    jsx: 'automatic',
  },
  optimizeDeps: {
    esbuildOptions: {
      loader: {
        '.js': 'jsx',
      },
    },
  },
})

