import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { VitePWA } from 'vite-plugin-pwa'
import http from 'node:http'

let backendPort = 8000;
function checkBackendPort() {
  const req = http.get('http://127.0.0.1:8000/api/schemes/', { timeout: 1000 }, (res) => {
    backendPort = 8000;
  });
  req.on('error', () => {
    const req2 = http.get('http://127.0.0.1:8001/api/schemes/', { timeout: 1000 }, (res) => {
      backendPort = 8001;
    });
    req2.on('error', () => {
      backendPort = 8000;
    });
  });
}
checkBackendPort();
setInterval(checkBackendPort, 4000);
export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      injectRegister: 'auto',
      devOptions: {
        enabled: true,
        navigateFallback: '/index.html',
      },
      includeAssets: ['icons/apple-touch-icon.png'],
      manifest: {
        name: 'GovScheme AI — Government Scheme Assistance Portal',
        short_name: 'GovScheme AI',
        description: 'Discover government welfare schemes you are eligible for, check document readiness, and apply with AI assistance.',
        theme_color: '#1e3a5f',
        background_color: '#f8fafc',
        display: 'standalone',
        orientation: 'portrait',
        start_url: '/',
        scope: '/',
        icons: [
          { src: '/icons/icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: '/icons/icon-512.png', sizes: '512x512', type: 'image/png' },
          { src: '/icons/icon-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,svg,png,woff2}'],
        navigateFallback: '/index.html',
        navigateFallbackDenylist: [/^\/api/],
        runtimeCaching: [
          {
            // Per-user data must never be served from cache to another session
            urlPattern: /\/api\/schemes\/(saved|admin)/,
            handler: 'NetworkOnly',
          },
          {
            // Public scheme catalogue: serve fresh when online, cached copy when offline
            urlPattern: /\/api\/schemes/,
            handler: 'NetworkFirst',
            options: {
              cacheName: 'govscheme-api-schemes',
              networkTimeoutSeconds: 5,
              expiration: { maxEntries: 300, maxAgeSeconds: 7 * 24 * 60 * 60 },
            },
          },
          {
            urlPattern: /^https:\/\/fonts\.googleapis\.com\/.*/i,
            handler: 'StaleWhileRevalidate',
            options: { cacheName: 'google-fonts-css' },
          },
          {
            urlPattern: /^https:\/\/fonts\.gstatic\.com\/.*/i,
            handler: 'CacheFirst',
            options: {
              cacheName: 'google-fonts-webfonts',
              expiration: { maxEntries: 20, maxAgeSeconds: 365 * 24 * 60 * 60 },
            },
          },
        ],
      },
    }),
  ],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
        router: () => `http://127.0.0.1:${backendPort}`,
      }
    }
  },
  preview: {
    port: 4173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
        router: () => `http://127.0.0.1:${backendPort}`,
      }
    }
  }
})
