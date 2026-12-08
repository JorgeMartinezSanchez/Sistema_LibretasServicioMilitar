import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import logoImg from '@/shared/assets/logo.png'
import './styles/App.css'

function App() {
  const navigate = useNavigate()

  return (
    <section id='title-bar'>
      <img id='title-bar__logo' src={logoImg}/>
      <button id='title-bar__login' onClick={() => navigate('/login')}>Iniciar Sesion</button>
    </section>
  )
}

export default App
