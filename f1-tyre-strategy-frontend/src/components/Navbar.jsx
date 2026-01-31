import { Link, useLocation } from 'react-router-dom'
export default function Navbar() {
  const location = useLocation()
  const currentPath = location.pathname

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <Link to="/" className="navbar-brand">
          F1 Strategy Predictor
        </Link>
        <div className="navbar-links">
          <Link
            to="/"
            className={`navbar-link ${currentPath === '/' ? 'navbar-link-active' : ''}`}>
            Dashboard
          </Link>
          <Link
            to="/realtime"
            className={`navbar-link ${currentPath === '/realtime' ? 'navbar-link-active' : ''}`}>
            Real-Time Monitor
          </Link>
        </div>
      </div>
    </nav>
  )
}
