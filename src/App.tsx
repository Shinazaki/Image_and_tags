import { BrowserRouter, Routes, Route, Link, useNavigate } from 'react-router-dom'
import HomePage from './pages/home/HomePage'
import NotFoundPage from './pages/not-found/NotFoundPage'
import './App.css'

function Navbar() {
  const navigate = useNavigate()

  return (
    <nav className="navbar">
      <Link to="/" className="logo">
        Image & Links
      </Link>
      <div className="navLinks">
        <Link to="/" className="navLink active">
          Главная
        </Link>
        <button className="navLink" onClick={() => navigate('/nonexistent')}>
          Страница 404
        </button>
      </div>
    </nav>
  )
}

function App() {
  return (
    <BrowserRouter>
      <main>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </main>
    </BrowserRouter>
  )
}

export default App
