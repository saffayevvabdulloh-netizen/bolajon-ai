import { Link, Outlet } from "react-router-dom";
import { Button } from "../ui/kit";
import { Logo } from "./Parts";

export default function PublicShell() {
  return (
    <>
      <a className="skip-link" href="#main">Asosiy qismga o'tish</a>
      <header className="pub-top">
        <Logo />
        <nav className="row" aria-label="Asosiy">
          <Button as="a" to="/login" variant="ghost" size="sm">Kirish</Button>
          <Button to="/register" variant="primary" size="sm">Boshlash</Button>
        </nav>
      </header>
      <main id="main" className="pub-main"><Outlet /></main>
      <footer className="pub-foot small muted">
        <span>© Zumrad</span>
        <Link to="/forgot">Parolni unutdingizmi?</Link>
      </footer>
    </>
  );
}
