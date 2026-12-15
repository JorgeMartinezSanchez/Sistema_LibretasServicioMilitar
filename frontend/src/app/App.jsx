import { Navigate, useNavigate } from 'react-router-dom'
import { useSession } from '@/entities/session'
import { ADMIN_PANEL_ROLES, ROLES } from '@/entities/user'
import { UserAccountMenu } from '@/features/auth/user-menu'
import logoImg from '@/shared/assets/logo.png'
import './styles/App.css'

function App() {
  const navigate = useNavigate()
  const { user, isLoading } = useSession()
  const usuarioDeLaApp = user && !ADMIN_PANEL_ROLES.includes(user.role) ? user : null

  if (!isLoading && user?.role === ROLES.REGISTRADOR) return <Navigate to="/registrador" replace />
  if (!isLoading && user?.role === ROLES.RECEPCIONISTA) return <Navigate to="/recepcionista" replace />
  if (!isLoading && user?.role === ROLES.ENTREGADOR) return <Navigate to="/entregador" replace />
  if (!isLoading && user?.role === ROLES.SUPERVISOR) return <Navigate to="/supervisor" replace />

  return (
    <div className="home-page">
      <header id="title-bar">
        <img id="title-bar__logo" src={logoImg} alt="Escudo de la Octava División" />
        {usuarioDeLaApp ? (
          <UserAccountMenu user={usuarioDeLaApp} />
        ) : (
          <button id="title-bar__login" onClick={() => navigate('/login')}>Iniciar Sesión</button>
        )}
      </header>
      <main className="home-page__message">
        {!isLoading && !usuarioDeLaApp && <p>Para continuar, tienes que iniciar sesión con una cuenta de usuario.</p>}
        {!isLoading && usuarioDeLaApp && <p>Tu sesión está iniciada. Bienvenido, {usuarioDeLaApp.first_name || usuarioDeLaApp.username}.</p>}
      </main>
    </div>
  )
}

export default App
