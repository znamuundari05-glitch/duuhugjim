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
  );
}
