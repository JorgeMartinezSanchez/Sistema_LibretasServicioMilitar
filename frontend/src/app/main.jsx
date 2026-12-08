import './styles/index.css'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter, RouterProvider } from 'react-router-dom'
import App from './App'
import LoginPage from '@/pages/login'
import { mainRouter } from '@/app/routers/mainRouter'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <RouterProvider router={mainRouter} />
  </StrictMode>
)