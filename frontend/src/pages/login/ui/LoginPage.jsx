import { zodResolver } from '@hookform/resolvers/zod'
import { useForm } from 'react-hook-form'
import { useNavigate } from 'react-router-dom'
import { loginSchema, useLogin } from '@/features/auth/login'
import { ADMIN_PANEL_ROLES } from '@/entities/user'
import { ADMIN_URL } from '@/shared/config'
import { applyServerErrors } from '@/shared/lib'
import './LoginPage.css'

function LoginPage() {
  const navigate = useNavigate()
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
      // ADMIN y SUPERVISOR van al panel (otra app / subdominio): recarga completa.
      // La cookie de sesión se comparte, así que el panel ya los reconoce.
      if (ADMIN_PANEL_ROLES.includes(user.role)) window.location.assign(ADMIN_URL)
      else navigate('/')
    } catch (error) {
      applyServerErrors(error, setError, ['email', 'password'])
    }
  })

  return (
    <div id='login-background'>
      <form id='login-form' onSubmit={onSubmit} noValidate>
        <h5>Inicia Sesion</h5>
        {errors.root?.server && <p className='login-error' role='alert'>{errors.root.server.message}</p>}
        <label htmlFor="login-email">Correo Electronico</label>
        <input
          type="email"
          id='login-email'
          autoComplete='email'
          aria-invalid={errors.email ? true : undefined}
          aria-describedby={errors.email ? 'login-email-error' : undefined}
          {...register('email')}
        />
        {errors.email && <p className='login-error' id='login-email-error'>{errors.email.message}</p>}
        <label htmlFor="login-password">Contraseña</label>
        <input
          type="password"
          id='login-password'
          autoComplete='current-password'
          aria-invalid={errors.password ? true : undefined}
          aria-describedby={errors.password ? 'login-password-error' : undefined}
          {...register('password')}
        />
        {errors.password && <p className='login-error' id='login-password-error'>{errors.password.message}</p>}

        <button id='login-button' type='submit' disabled={isSubmitting}>
          {isSubmitting ? 'Ingresando…' : 'Iniciar Sesion'}
        </button>
      </form>
    </div>
  )
}

export default LoginPage
