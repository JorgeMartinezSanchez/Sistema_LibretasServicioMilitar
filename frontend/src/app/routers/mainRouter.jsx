import { createBrowserRouter } from 'react-router-dom'
import App from '@/app/App'
import LoginPage from '@/pages/login'

export const mainRouter = createBrowserRouter([
  { path: '/', element: <App /> },
  { path: '/login', element: <LoginPage /> },
])