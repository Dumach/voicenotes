// frontend/vite.config.js
import path from "node:path";
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'
import vueDevTools from "vite-plugin-vue-devtools"

export default defineConfig({
  plugins: [vue(), tailwindcss(), vueDevTools(),],
  build: {
    outDir: 'dist',
  },
  resolve: {
    alias: {
      "@": path.resolve(import.meta.dirname, "./src"),
    },
  },
})
