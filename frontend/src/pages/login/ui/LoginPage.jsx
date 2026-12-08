import { useState } from 'react'
import logoImg from '@/shared/assets/logo.png'
import './styles/App.css'

function LoginPage() {

  return (
    <section id='title-bar'>
      <img id='title-bar__logo' src={logoImg}/>
      <button id='title-bar__login'>Iniciar Sesion</button>
    </section>
  )
}

export default LoginPage
