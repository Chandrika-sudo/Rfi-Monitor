import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: { proxy: { '/api': { target: process.env.API_PROXY || 'http://localhost:8000', changeOrigin: true } } },
  build: { rollupOptions: { output: { manualChunks: { charts: ['recharts'], query: ['@tanstack/react-query'], router: ['react-router-dom'] } } } },
  test: { environment: 'jsdom', setupFiles: './tests/setup.js', include: ['tests/**/*.test.{js,jsx}'] },
});
