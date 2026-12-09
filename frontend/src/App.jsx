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
  );
}
