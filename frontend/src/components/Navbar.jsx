import { Link, NavLink, useSearchParams } from "react-router-dom";
import { MOCK } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { CATEGORIES, isCategory, loadSettings } from "../lib/constants";
import { GameIcon, LoginIcon, LogoIcon, LogoutIcon, TrophyIcon, UsersIcon } from "./Icons";

export default function Navbar() {
  const { user, logout } = useAuth();
  const [params] = useSearchParams();
  // Ангилал нь URL-д (?cat=...) байна. Байхгүй бол сүүлд сонгосныг нь тодруулна.
  const cat = params.get("cat");
  const activeCat = isCategory(cat) ? cat : loadSettings().category;

  return (
    <header className="navbar">
      <Link to="/" className="logo" aria-label="Аялгуу, нүүр хуудас">
        <LogoIcon />
        <span>аялгуу</span>
      </Link>
      <div className="nav-right">
        <nav className="nav-pill">
          <NavLink to={`/?cat=${activeCat}`} end><GameIcon /><span>Тоглох</span></NavLink>
          <NavLink to="/leaderboard"><TrophyIcon /><span>Шилдгүүд</span></NavLink>
          {!MOCK && <NavLink to="/lobby"><UsersIcon /><span>Найзуудтайгаа</span></NavLink>}
        </nav>
        <nav className="nav-pill cat-pill" aria-label="Дууны ангилал">
          {CATEGORIES.map((c) => (
            <Link
              key={c.key}
              to={`/?cat=${c.key}`}
              title={c.desc}
              className={c.key === activeCat ? "active" : undefined}
              aria-current={c.key === activeCat ? "page" : undefined}
            >
              <span>{c.label}</span>
            </Link>
          ))}
        </nav>
        {user ? (
          <div className="user-chip">
            <span className="avatar">{user.username[0].toUpperCase()}</span>
            <span className="user-name">{user.username}</span>
            <button className="nav-icon-btn" onClick={logout} aria-label="Гарах" title="Гарах"><LogoutIcon /></button>
          </div>
        ) : (
          <NavLink to="/login" className="nav-cta"><LoginIcon /><span>Нэвтрэх</span></NavLink>
        )}
      </div>
    </header>
  );
}
