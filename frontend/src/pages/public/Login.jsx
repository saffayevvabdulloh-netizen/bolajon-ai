import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth, homeFor } from "../../auth/AuthContext";
import { Banner, Button, Field } from "../../ui/kit";
import Mascot from "../../ui/Mascot";
import { useTitle } from "../../hooks/useApi";
import { AuthCard, FormError } from "./AuthParts";

export default function Login() {
  useTitle("Kirish");
  const { login } = useAuth();
  const nav = useNavigate();
  const loc = useLocation();
  const [f, setF] = useState({ username: loc.state?.username || "", password: "" });
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);
  const set = (k) => (e) => setF((s) => ({ ...s, [k]: e.target.value }));

  async function submit(e) {
    e.preventDefault();
    if (busy) return;
    setBusy(true); setErr(null);
    try {
      const u = await login(f.username.trim(), f.password);
      const from = loc.state?.from;
      nav(from && from.startsWith(u.role === "teacher" ? "/teach" : "/app") ? from : homeFor(u), { replace: true });
    } catch (e2) {
      if (e2.code === "telegram_not_verified") {
        nav("/verify", { state: { username: f.username.trim(), link: e2.data.telegram_link } });
      } else { setErr(e2); setBusy(false); }
    }
  }

  return (
    <AuthCard title="Qaytganingdan xursandmiz!" lead="Hisobingizga kiring." mascot={<Mascot mood="happy" size={200} className="mascot--bob" />}>
      {loc.state?.justVerified && <Banner tone="ok">Telegram tasdiqlandi. Endi kirishingiz mumkin!</Banner>}
      {loc.state?.passwordReset && <Banner tone="ok">Parol o'zgartirildi. Yangi parol bilan kiring.</Banner>}
      <form className="stack" onSubmit={submit} noValidate>
        <Field label="Foydalanuvchi nomi"><input className="input" value={f.username} onChange={set("username")} autoComplete="username" autoCapitalize="none" required /></Field>
        <Field label="Parol"><input className="input" type="password" value={f.password} onChange={set("password")} autoComplete="current-password" required /></Field>
        <FormError error={err} />
        <Button type="submit" variant="primary" size="lg" loading={busy} disabled={!f.username || !f.password} block>Kirish</Button>
      </form>
      <p className="small muted center">
        Hisobingiz yo'qmi? <Link to="/register"><b>Ro'yxatdan o'ting</b></Link> · <Link to="/forgot">Parolni unutdim</Link>
      </p>
    </AuthCard>
  );
}
