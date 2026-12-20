import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const backendTarget = 'http://localhost:8000'
const apiPrefixes = ['/auth', '/profile', '/posts', '/tags', '/admin']

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: Object.fromEntries(
      apiPrefixes.map((prefix) => [
        prefix,
        { target: backendTarget, changeOrigin: true },
      ]),
    ),
  },
})
