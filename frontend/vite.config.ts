import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig(({ mode }) => {
  const isProduction = mode === 'production';
  
  return {
    plugins: [
      react({
        babel: isProduction ? {
          plugins: [
            'babel-plugin-transform-remove-console',
            'babel-plugin-transform-react-remove-prop-types'
          ]
        } : {}
      })
    ],
    
    // Build optimizations
    esbuild: {
      drop: isProduction ? ['console', 'debugger'] : [],
      target: 'es2020',
      treeShaking: true,
    },
    
    // Production build settings
    build: {
      target: 'es2020',
      minify: isProduction ? 'terser' : 'esbuild',
      sourcemap: !isProduction,
      rollupOptions: {
        output: {
          manualChunks: {
            vendor: ['react', 'react-dom', 'react-router-dom'],
            // Add other large dependencies here
          },
        },
      },
      terserOptions: isProduction ? {
        compress: {
          drop_console: true,
          drop_debugger: true,
          pure_funcs: ['console.log', 'console.info'],
        },
        format: {
          comments: false,
        },
      } : undefined,
      chunkSizeWarningLimit: 1000, // in kB
      reportCompressedSize: false,
    },
    
    // Server configuration
    server: {
      port: 5173,
      host: '0.0.0.0',
      strictPort: true,
      open: false, // Disable auto-open in browser since we're in Docker
      allowedHosts: [
        'cool-steel.gl.at.ply.gg',
        '.ngrok-free.app'  // Allows all ngrok subdomains
      ],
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
    
    // Environment variables
    define: {
      'import.meta.env.VITE_API_BASE_URL': JSON.stringify('http://localhost:5000/api/v1')
    }
  };
});