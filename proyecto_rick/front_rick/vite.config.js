import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const proxy = {
  '/api/rick': 'http://127.0.0.1:8003',
}

export default defineConfig({
  plugins: [react()],
  server: { proxy },
  preview: { proxy },
})
