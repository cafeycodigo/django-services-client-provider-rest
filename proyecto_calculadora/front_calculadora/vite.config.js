import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const proxy = {
  '/api/proveedor': 'http://127.0.0.1:8004',
}

export default defineConfig({
  plugins: [react()],
  server: { proxy },
  preview: { proxy },
})
