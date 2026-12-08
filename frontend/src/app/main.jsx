import './styles/index.css'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { RouterProvider } from 'react-router-dom'
import { IS_ADMIN } from '@/shared/config/env'
import { QueryProvider } from '@/app/providers/QueryProvider'

// El mismo código se compila dos veces (ver Dockerfile):
//   APP=main  -> dominio.com        (mainRouter)
//   APP=admin -> admin.dominio.com  (adminRouter)
// Con import() dinámico cada build solo descarga el router que le toca.
const loadRouter = IS_ADMIN
  ? () => import('@/app/routers/adminRouter').then((m) => m.adminRouter)
  : () => import('@/app/routers/mainRouter').then((m) => m.mainRouter)

loadRouter().then((router) => {
  createRoot(document.getElementById('root')).render(
    <StrictMode>
      <QueryProvider>
        <RouterProvider router={router} />
      </QueryProvider>
    </StrictMode>
  )
})
