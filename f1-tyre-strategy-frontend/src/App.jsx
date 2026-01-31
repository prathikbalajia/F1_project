import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import DashboardPage from './pages/DashboardPage'
import RealTimePage from './pages/RealTimePage'
import './styles.css'

/**
 * App.jsx (main component)
 * - Sets up React Router for multi-page navigation
 * - Renders Navbar on all pages
 * - Defines routes for Dashboard and Real-Time Monitor
 */
export default function App() {
  return (
    <div className="app">
      {/* Navbar persists across all pages */}
      <Navbar />

      {/* Routes define which component to show for each URL path */}
      <Routes>
        {/* Default route: Dashboard page */}
        <Route path="/" element={<DashboardPage />} />

        {/* Real-time monitoring page */}
        <Route path="/realtime" element={<RealTimePage />} />
      </Routes>
    </div>
  )
}
