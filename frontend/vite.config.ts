import { defineConfig } from 'vite';
import preact from '@preact/preset-vite';
import { visualizer } from 'rollup-plugin-visualizer';

export default defineConfig(({ mode }) => {
  const isProduction = mode === 'production';

  return {
    plugins: [
      preact(),
      visualizer({
        filename: 'stats.html',
        open: true,
      }),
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
      terserOptions: isProduction
        ? {
            compress: {
              drop_console: true,
              drop_debugger: true,
              pure_funcs: ['console.log', 'console.info'],
            },
            format: {
              comments: false,
            },
          }
        : undefined,
      chunkSizeWarningLimit: 1000, // in kB
      reportCompressedSize: false,
    },

    // Server configuration
    server: {
      port: 5173,
      host: '0.0.0.0',
      strictPort: true,
      open: false, // Do not hijack the browser when the dev server starts
      allowedHosts: [
        'cool-steel.gl.at.ply.gg',
        '.ngrok-free.app', // Allows all ngrok subdomains
      ],
      hmr: {
        clientPort: 80, // HMR connects on the port the tunnel exposes, not Vite's
        overlay: false, // Disable error overlay to reduce HMR noise
      },
      proxy: {
        '/api': {
          target: 'http://localhost:5000', // Backend is running on host machine
          changeOrigin: true,
          secure: false,
          ws: true,
        },
      },
    },

    // Environment variables
    define: {
      'import.meta.env.VITE_API_BASE_URL': JSON.stringify(
        'http://localhost:5000/api/v1'
      ),
    },

    resolve: {
      alias: {
        'react': 'preact/compat',
        'react-dom/test-utils': 'preact/test-utils',
        'react-dom': 'preact/compat',
      },
    },
  };
});