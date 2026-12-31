import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const backend = 'http://127.0.0.1:8000'

export default defineConfig({
  base: '/app/',
  plugins: [react(), tailwindcss()],
  server: {
    proxy: Object.fromEntries(
      ['/session', '/emails', '/stats', '/providers', '/gmail', '/auth'].map((path) => [
        path,
        backend,
      ]),
    ),
  },
})
