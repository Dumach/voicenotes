// frontend/vite.config.js
import path from "node:path";
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'
import vueDevTools from "vite-plugin-vue-devtools"

export default defineConfig({
  plugins: [vue(), tailwindcss(), vueDevTools(),],
  server: {
    proxy: {
      // The frontend uses relative /api URLs; on the dev server (:5173)
      // forward them to the backend instead of letting Vite answer.
      // Override the target with VOICENOTES_API_URL.
      '/api': {
        target: process.env.VOICENOTES_API_URL ?? 'http://127.0.0.1:8021',
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: 'dist',
  },
  resolve: {
    alias: {
      "@": path.resolve(import.meta.dirname, "./src"),
    },
  },
})
