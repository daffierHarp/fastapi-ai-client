import { HashRouter as Router, Routes, Route, Navigate, Link } from 'react-router-dom';
import SetupPage from './pages/SetupPage';
import ChatPage from './pages/ChatPage';

function App() {
  return (
    <Router>
      <div className="d-flex flex-column min-vh-100 bg-light">
        <nav className="navbar navbar-expand-lg navbar-dark bg-dark shadow-sm">
          <div className="container">
            <Link className="navbar-brand d-flex align-items-center gap-2" to="/setup">
              <span style={{ fontSize: '1.4rem' }}>🤖</span>
              <span className="fw-bold tracking-tight">fastapi-ai-client</span>
            </Link>
            <div className="navbar-nav ms-auto gap-2">
              <Link className="btn btn-outline-light btn-sm px-3" to="/setup">Setup</Link>
              <Link className="btn btn-primary btn-sm px-3" to="/chat">Chat Workbench</Link>
            </div>
          </div>
        </nav>

        <main className="flex-grow-1 py-4">
          <Routes>
            <Route path="/setup" element={<SetupPage />} />
            <Route path="/chat" element={<ChatPage />} />
            <Route path="*" element={<Navigate to="/setup" replace />} />
          </Routes>
        </main>

        <footer className="bg-white border-top py-3 text-center text-muted mt-auto">
          <small>© 2026 fastapi-ai-client. Released under the MIT License.</small>
        </footer>
      </div>
    </Router>
  );
}

export default App;
