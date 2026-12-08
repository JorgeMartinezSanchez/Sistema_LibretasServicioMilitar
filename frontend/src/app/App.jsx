import { useState } from 'react'
import heroImg from '@/shared/assets/Logo_Ejército_de_Bolivia.png'
import './styles/App.css'

function App() {


  return (
    <section id='title-bar'>
      <img id='title-bar__logo' src={heroImg}/>
      <button id='title-bar__login'>Iniciar Sesion</button>
    </section>
  )
}

export default App
