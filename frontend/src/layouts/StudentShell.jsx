import { useEffect, useRef } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import Avatar from "../ui/Avatar";
import Icon from "../ui/Icon";
import { nameOf } from "../utils/format";
import { Logo, SoundToggle } from "./Parts";

const NAV = [
  { to: "/app", end: true, icon: "home", label: "Bosh" },
  { to: "/app/games", icon: "gamepad", label: "O'yinlar" },
  { to: "/app/lessons", icon: "book", label: "Darslar" },
  { to: "/app/progress", icon: "trophy", label: "Yutuqlar" },
  { to: "/app/profile", icon: "user", label: "Men" },
];

export default function StudentShell() {
  const { user } = useAuth();
  const main = useRef(null);
  const { pathname } = useLocation();
  useEffect(() => { main.current?.focus({ preventScroll: true }); window.scrollTo(0, 0); }, [pathname]);
  return (
    <div className="s-shell">
      <a className="skip-link" href="#main">Asosiy qismga o'tish</a>
      <header className="s-top">
        <Logo to="/app" />
        <div className="row" style={{ "--gap": "0.25rem" }}>
          <SoundToggle />
          <NavLink to="/app/profile" className="s-me" aria-label="Profil">
            <Avatar name={user.avatar} label={nameOf(user)} size={40} />
          </NavLink>
        </div>
      </header>
      <nav className="s-nav" aria-label="Bo'limlar">
        {NAV.map((n) => (
          <NavLink key={n.to} to={n.to} end={n.end} className="s-nav__item">
            <Icon name={n.icon} size={24} /><span>{n.label}</span>
          </NavLink>
        ))}
      </nav>
      <main id="main" ref={main} tabIndex={-1} className="s-main"><Outlet /></main>
    </div>
  );
}
