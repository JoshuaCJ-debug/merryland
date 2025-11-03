# Frontend Performance Optimizations

## Core Technologies
- **Node.js**: v20.19.0
- **Vite**: v7.1.12
- **Preact**: v10.27.2 (React replacement)
- **React Router**: v6.14.1 with code splitting

## Key Optimizations

### 1. Preact Integration
- Replaced React DOM with Preact for smaller bundle size
- Using `@preact/preset-vite` for optimal Vite integration
- **Impact**: Reduces bundle size by ~30-40% compared to React

### 2. Code Splitting & Lazy Loading
- Route-based code splitting using `React.lazy()`
- Suspense boundaries with loading states
- Dynamic imports for all route components
- **Impact**: Faster initial page load by only loading necessary code

### 3. Build Optimizations (vite.config.ts)
```typescript
// Production build settings
build: {
  target: 'es2020',
  minify: isProduction ? 'terser' : 'esbuild',
  sourcemap: !isProduction,
  terserOptions: {
    compress: {
      drop_console: true,
      drop_debugger: true,
      pure_funcs: ['console.log', 'console.info'],
    },
    format: {
      comments: false,
    },
  },
  chunkSizeWarningLimit: 1000,
  reportCompressedSize: false,
},
```

### 4. Bundle Analysis
- Rollup Visualizer integration
- Generates `stats.html` in build directory
- **Usage**: Run build then open `stats.html` in browser

## Development Guidelines

### Adding New Routes
1. Use dynamic imports:
   ```typescript
   const NewPage = lazy(() => import('./pages/NewPage'));
   ```
2. Wrap in Suspense:
   ```tsx
   <Suspense fallback={<LoadingSpinner />}>
     <NewPage />
   </Suspense>
   ```

### Performance Monitoring
1. Check bundle size after adding dependencies:
   ```bash
   npm run build
   # Then open dist/stats.html
   ```
2. Look for large dependencies that could be lazy-loaded

## Best Practices
- Keep initial bundle under 100KB gzipped
- Use `useMemo` and `useCallback` for expensive calculations
- Profile with Chrome DevTools regularly
- Test with Lighthouse for performance metrics

## Future Optimizations
- Consider `@preact/compressed-route` for route-based compression
- Implement service worker for offline support
- Explore React Server Components when available in Preact

## Version History
- **2025-11-03**: Initial optimization pass with Preact and code splitting
- **2025-11-03**: Added bundle analysis and production optimizations
