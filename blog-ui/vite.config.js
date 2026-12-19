import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

/**
 * The browser calls /api/* on the Vite origin. Vite proxies that to Django
 * and injects the secret X-API-Key header here, on the server. The key is
 * read from blog-ui/.env (gitignored) and never reaches the bundle.
 */
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const target = env.API_PROXY_TARGET || 'http://127.0.0.1:8000'
  const apiKey = env.BLOG_API_KEY || ''

  if (!apiKey) {
    console.warn(
      '\n[blog-ui] BLOG_API_KEY is not set. Copy .env.example to .env and set it,\n' +
        'or /api requests will be rejected by Django with 403.\n',
    )
  }

  return {
    plugins: [react()],
    server: {
      port: 5173,
      proxy: {
        '/api': {
          target,
          changeOrigin: false,
          configure: (proxy) => {
            proxy.on('proxyReq', (proxyReq) => {
              if (apiKey) proxyReq.setHeader('X-API-Key', apiKey)
            })
          },
        },
      },
    },
    // Same proxy for `vite preview`, so a production build can be checked locally.
    preview: {
      port: 4173,
      proxy: {
        '/api': {
          target,
          changeOrigin: false,
          configure: (proxy) => {
            proxy.on('proxyReq', (proxyReq) => {
              if (apiKey) proxyReq.setHeader('X-API-Key', apiKey)
            })
          },
        },
      },
    },
  }
})