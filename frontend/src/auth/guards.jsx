import { Navigate, Outlet, useLocation } from "react-router-dom";
import Mascot from "../ui/Mascot";
import { Button } from "../ui/kit";
import { homeFor, useAuth } from "./AuthContext";

export function FullLoader({ text = "Yuklanmoqda..." }) {
  return (
    <div className="full-center" role="status">
      <Mascot mood="happy" size={110} className="mascot--bob" />
      <p className="muted">{text}</p>
    </div>
  );
}

function BootError({ onRetry, message }) {
  return (
    <div className="full-center" role="alert">
      <Mascot mood="think" size={110} />
      <h2>Serverga ulanib bo'lmadi</h2>
      <p className="muted">{message}</p>
      <Button icon="refresh" variant="primary" onClick={onRetry}>Qayta urinish</Button>
    </div>
  );
}

export function RequireRole({ role }) {
  const { status, user, error, retry } = useAuth();
  const loc = useLocation();
  if (status === "loading") return <FullLoader />;
  if (status === "error") return <BootError onRetry={retry} message={error?.message} />;
  if (status !== "authed") return <Navigate to="/login" replace state={{ from: loc.pathname + loc.search }} />;
  if (user.role !== role) return <Navigate to={homeFor(user)} replace />;
  return <Outlet />;
}

export function GuestOnly() {
  const { status, user, error, retry } = useAuth();
  if (status === "loading") return <FullLoader />;
  if (status === "error") return <BootError onRetry={retry} message={error?.message} />;
  if (status === "authed") return <Navigate to={homeFor(user)} replace />;
  return <Outlet />;
}
