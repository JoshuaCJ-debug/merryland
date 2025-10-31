import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    host: '0.0.0.0',
    strictPort: true,
    open: false, // Disable auto-open in browser since we're in Docker
    hmr: {
      clientPort: 80, // Important for HMR to work in Docker
      overlay: false, // Disable error overlay to reduce HMR noise
    },
    proxy: {
      '/api': {
        target: 'http://localhost:5000', // Backend is running on host machine
        changeOrigin: true,
        secure: false,
        ws: true,
      }
    }
  },
  define: {
    'import.meta.env.VITE_API_BASE_URL': JSON.stringify('http://localhost:5000/api/v1')
  }
})