<<<<<<< HEAD
import { Navigate, Route, Routes } from "react-router-dom";
import { MOCK } from "./api/client";
import Footer from "./components/Footer";
import Navbar from "./components/Navbar";
import { useAuth } from "./context/AuthContext";
import GameRoom from "./pages/GameRoom";
import Home from "./pages/Home";
import Leaderboard from "./pages/Leaderboard";
import Lobby from "./pages/Lobby";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Verify from "./pages/Verify";

function PrivateRoute({ children }) {
  const { user } = useAuth();
  return user ? children : <Navigate to="/login" replace />;
}

export default function App() {
  return (
    <>
      <div className="stage-light" aria-hidden="true" />
      <div className="app">
        <Navbar />
        <main className="container">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/play/:id" element={<Navigate to="/" replace />} />
            <Route path="/leaderboard" element={<Leaderboard />} />
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/verify" element={<Verify />} />
            {!MOCK && <Route path="/lobby" element={<PrivateRoute><Lobby /></PrivateRoute>} />}
            {!MOCK && <Route path="/room/:code" element={<PrivateRoute><GameRoom /></PrivateRoute>} />}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </>
=======
import { Link, Route, Routes } from "react-router-dom";
import Home from "./pages/Home.jsx";
import Game from "./pages/Game.jsx";
import Leaderboard from "./pages/Leaderboard.jsx";

export default function App() {
  return (
    <div className="app">
      <header className="header">
        <Link to="/" className="logo">🎵 Дуу Таа</Link>
        <nav>
          <Link to="/">Тоглох</Link>
          <Link to="/leaderboard">Шилдэгүүд</Link>
        </nav>
      </header>
      <main className="main">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/game/:id" element={<Game />} />
          <Route path="/leaderboard" element={<Leaderboard />} />
        </Routes>
      </main>
    </div>
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
  );
}
