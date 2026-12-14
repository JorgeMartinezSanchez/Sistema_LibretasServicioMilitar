import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'
import { fileURLToPath, URL } from 'node:url'
import { existsSync } from 'node:fs'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  // En el checkout local, el único .env vive en la raíz del repositorio.
  // En Docker Compose, esa configuración se inyecta como variables de entorno.
  const rootEnvDir = fileURLToPath(new URL('../', import.meta.url))
  const envDir = existsSync(new URL('../.env', import.meta.url)) ? rootEnvDir : process.cwd()
  const env = loadEnv(mode, envDir, '')
  const app = process.env.VITE_APP || env.VITE_APP || (mode === 'admin' ? 'admin' : 'main')
  // Puertos de desarrollo: Django en 8000 y Flask en 5000 (los mismos que usa nginx).
  const djangoTarget = env.DEV_DJANGO_TARGET || 'http://localhost:8000'
  const flaskTarget = env.DEV_FLASK_TARGET || 'http://localhost:5000'

  return {
    envDir,
    define: {
      'import.meta.env.VITE_APP': JSON.stringify(app),
    },
    plugins: [react()],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url)),
      },
    },
    server: {
      // En Docker sobre Windows/macOS los cambios de archivos montados no
      // siempre llegan al contenedor: DEV_USE_POLLING=true los revisa cada 300 ms.
      watch: env.DEV_USE_POLLING === 'true' ? { usePolling: true, interval: 300 } : undefined,
      // Con VITE_USE_MOCKS=false y sin VITE_DJANGO_URL, el frontend llama a /api
      // en su mismo origen y Vite lo reenvía a Django: así no hacen falta CORS
      // y la cookie del JWT queda en el dominio del frontend.
      proxy: {
        '/api': { target: djangoTarget, changeOrigin: false },
        '/flask': {
          target: flaskTarget,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/flask/, ''),
        },
      },
    },
  }
})
