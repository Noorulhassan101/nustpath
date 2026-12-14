import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // During `npm run dev`, send /api requests to the local Flask server
    proxy: { '/api': 'http://127.0.0.1:5000' },
    // the Theory tab bundles ../docs/algorithms/*.md, outside this folder
    fs: { allow: ['..'] },
  },
})
