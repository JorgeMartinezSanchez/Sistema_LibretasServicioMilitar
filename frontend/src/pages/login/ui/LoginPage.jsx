import { zodResolver } from '@hookform/resolvers/zod'
import { useForm } from 'react-hook-form'
import { useNavigate } from 'react-router-dom'
import { useQueryClient } from '@tanstack/react-query'
import { loginSchema, useLogin } from '@/features/auth/login'
import { ADMIN_PANEL_ROLES } from '@/entities/user'
import { ROLES } from '@/entities/user'
import { logout, sessionKeys } from '@/entities/session'
import { applyServerErrors } from '@/shared/lib'
import logo from '@/shared/assets/logo.png'
import './LoginPage.css'

function LoginPage() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const loginMutation = useLogin()
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(loginSchema), defaultValues: { email: '', password: '' } })

  const onSubmit = handleSubmit(async (values) => {
    try {
      const { user } = await loginMutation.mutateAsync(values)
      // Solo ADMIN puede entrar al panel (otra app / subdominio).
      if (ADMIN_PANEL_ROLES.includes(user.role)) {
        try {
          await logout()
        } catch {
          // Se muestra el error de acceso al panel aunque el logout remoto falle.
        } finally {
          queryClient.setQueryData(sessionKeys.me, null)
        }
        setError('root.server', {
          type: 'manual',
          message: 'Para acceder como administrador, debes de entrar al panel de administrador',
        })
        return
      }
      navigate(user.role === ROLES.REGISTRADOR ? '/registrador' : user.role === ROLES.RECEPCIONISTA ? '/recepcionista' : user.role === ROLES.ENTREGADOR ? '/entregador' : user.role === ROLES.SUPERVISOR ? '/supervisor' : '/')
    } catch (error) {
      applyServerErrors(error, setError, ['email', 'password'])
    }
  })

  return (
    <main className="public-login">
      <section className="public-login__identity" aria-label="Servicio Militar">
        <div className="public-login__brand">
          <img src={logo} alt="Escudo de la Octava División" />
          <div><strong>Libretas</strong><span>Servicio Militar</span></div>
        </div>
        <div className="public-login__message">
          <span className="public-login__eyebrow">Octava División</span>
          <h1>Gestión de libretas<br />de servicio militar</h1>
          <p>Plataforma institucional para el registro y seguimiento de trámites.</p>
        </div>
        <span className="public-login__footer">Acceso seguro · Sistema institucional</span>
      </section>

      <section className="public-login__content">
        <form className="public-login__card" onSubmit={onSubmit} noValidate>
          <div className="public-login__card-heading">
            <span className="public-login__eyebrow">Bienvenido</span>
            <h2>Inicia sesión</h2>
            <p>Ingresa tus credenciales para continuar.</p>
          </div>
          {errors.root?.server && <p className='login-error' role='alert'>{errors.root.server.message}</p>}
          <div className="public-login__field">
            <label htmlFor="login-email">Correo electrónico</label>
            <input
              type="email"
              id='login-email'
              autoComplete='email'
              placeholder="nombre@institucion.bo"
              aria-invalid={errors.email ? true : undefined}
              aria-describedby={errors.email ? 'login-email-error' : undefined}
              {...register('email')}
            />
            {errors.email && <p className='login-error' id='login-email-error'>{errors.email.message}</p>}
          </div>
          <div className="public-login__field">
            <label htmlFor="login-password">Contraseña</label>
            <input
              type="password"
              id='login-password'
              autoComplete='current-password'
              placeholder="Ingresa tu contraseña"
              aria-invalid={errors.password ? true : undefined}
              aria-describedby={errors.password ? 'login-password-error' : undefined}
              {...register('password')}
            />
            {errors.password && <p className='login-error' id='login-password-error'>{errors.password.message}</p>}
          </div>
          <button className="public-login__submit" type='submit' disabled={isSubmitting}>
            {isSubmitting ? 'Ingresando…' : 'Ingresar al sistema'}
            {!isSubmitting && <span aria-hidden="true">→</span>}
          </button>
          <p className="public-login__security"><span aria-hidden="true">▣</span> Tus credenciales se transmiten de forma segura.</p>
        </form>
      </section>
    </main>
  )
}

export default LoginPage
