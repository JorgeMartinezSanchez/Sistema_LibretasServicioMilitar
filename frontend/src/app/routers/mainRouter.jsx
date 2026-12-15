import { createBrowserRouter } from 'react-router-dom'
import App from '@/app/App'
import LoginPage from '@/pages/login'
import { RequireRole } from '@/features/auth/require-role'
import { ROLES } from '@/entities/user'
import { RegistradorPage } from '@/pages/registrador'
import { RecepcionistaPage } from '@/pages/recepcionista'
import { EntregadorPage } from '@/pages/entregador'
import { SupervisorPage } from '@/pages/supervisor'

export const mainRouter = createBrowserRouter([
  { path: '/', element: <App /> },
  { path: '/login', element: <LoginPage /> },
  { path: '/registrador', element: <RequireRole roles={[ROLES.REGISTRADOR]}><RegistradorPage /></RequireRole> },
  { path: '/recepcionista', element: <RequireRole roles={[ROLES.RECEPCIONISTA]}><RecepcionistaPage /></RequireRole> },
  { path: '/entregador', element: <RequireRole roles={[ROLES.ENTREGADOR]}><EntregadorPage /></RequireRole> },
  { path: '/supervisor', element: <RequireRole roles={[ROLES.SUPERVISOR]}><SupervisorPage /></RequireRole> },
])
