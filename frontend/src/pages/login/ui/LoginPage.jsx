import { useState } from 'react'
import logoImg from '@/shared/assets/logo.png'

function LoginPage() {

  return (
    <div id='login-background'>
      <form id='login-form'>
        <h5>Inicia Sesion</h5>
        <label for="login-email">Correo Electronico</label>
        <input type="email" id='login-email'/>
        <label for="login-password">Contraseña</label>
        <input type="password" id='login-password'/>

        <button id='login-button'>Iniciar Sesion</button>
      </form>
    </div>
  )
}

export default LoginPage
