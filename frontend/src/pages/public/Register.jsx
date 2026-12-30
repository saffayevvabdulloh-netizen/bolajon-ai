import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../../api/client";
import { homeFor, useAuth } from "../../auth/AuthContext";
import Icon from "../../ui/Icon";
import { Button, Field } from "../../ui/kit";
import Mascot from "../../ui/Mascot";
import { useTitle } from "../../hooks/useApi";
import { AuthCard, FormError } from "./AuthParts";

const ROLES = [
  { v: "student", t: "O'quvchiman", d: "O'ynayman va o'rganaman", icon: "gamepad", tone: "emerald" },
  { v: "teacher", t: "O'qituvchiman", d: "O'yin yarataman, sinfni kuzataman", icon: "class", tone: "grape" },
];

export default function Register() {
  useTitle("Ro'yxatdan o'tish");
  const nav = useNavigate();
  const { login } = useAuth();
  const [f, setF] = useState({ role: "student", first_name: "", last_name: "", username: "", password: "" });
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);
  const set = (k) => (e) => setF((s) => ({ ...s, [k]: e.target.value }));
  const fe = err?.fields || {};

  async function submit(e) {
    e.preventDefault();
    if (busy) return;
    setBusy(true); setErr(null);
    const body = { ...f, username: f.username.trim(), first_name: f.first_name.trim(), last_name: f.last_name.trim() };
    try {
      const r = await api.post("/register/", body, { auth: false });
      if (r.needs_telegram_verification) {
        nav("/verify", { state: { username: body.username, link: r.telegram_link, fresh: true } });
      } else {
        const u = await login(body.username, body.password);   // dev mode: account is active immediately
        nav(homeFor(u), { replace: true });
      }
    } catch (e2) { setErr(e2); setBusy(false); }
  }

  return (
    <AuthCard title="Zumradga xush kelibsiz!" lead="Bir daqiqada hisob oching." mascot={<Mascot mood="cheer" size={200} />}>
      <form className="stack" onSubmit={submit} noValidate>
        <fieldset className="roles">
          <legend className="label">Siz kimsiz?</legend>
          {ROLES.map((r) => (
            <label key={r.v} className={`role ${f.role === r.v ? "is-on" : ""}`} data-tone={r.tone}>
              <input type="radio" name="role" value={r.v} checked={f.role === r.v} onChange={set("role")} />
              <Icon name={r.icon} size={26} />
              <span><b>{r.t}</b><small>{r.d}</small></span>
            </label>
          ))}
        </fieldset>
        <div className="grid-2">
          <Field label="Ism" error={fe.first_name}><input className="input" value={f.first_name} onChange={set("first_name")} autoComplete="given-name" maxLength={150} /></Field>
          <Field label="Familiya" error={fe.last_name}><input className="input" value={f.last_name} onChange={set("last_name")} autoComplete="family-name" maxLength={150} /></Field>
        </div>
        <Field label="Foydalanuvchi nomi" error={fe.username} hint="Kirish uchun ishlatiladi. Harf, raqam va _ mumkin."><input className="input" value={f.username} onChange={set("username")} autoComplete="username" autoCapitalize="none" required maxLength={150} /></Field>
        <Field label="Parol" error={fe.password} hint="Kamida 8 belgi; oddiy parollar (12345678) qabul qilinmaydi."><input className="input" type="password" value={f.password} onChange={set("password")} autoComplete="new-password" required /></Field>
        {!Object.keys(fe).length && <FormError error={err} />}
        <Button type="submit" variant="primary" size="lg" loading={busy} disabled={!f.username || !f.password} block>Ro'yxatdan o'tish</Button>
      </form>
      <p className="small muted center">Hisobingiz bormi? <Link to="/login"><b>Kirish</b></Link></p>
    </AuthCard>
  );
}
