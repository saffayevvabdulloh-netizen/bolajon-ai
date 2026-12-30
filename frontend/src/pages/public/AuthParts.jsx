import { Banner } from "../../ui/kit";

export const AuthCard = ({ title, lead, children, mascot }) => (
  <div className="auth">
    <div className="auth__side" aria-hidden="true">{mascot}</div>
    <div className="card auth__card stack" style={{ "--gap": "1.1rem" }}>
      <div className="stack" style={{ "--gap": "0.3rem" }}>
        <h1 className="auth__title">{title}</h1>
        {lead && <p className="muted">{lead}</p>}
      </div>
      {children}
    </div>
  </div>
);

export const FormError = ({ error }) => (error ? <Banner tone="error">{error.message || String(error)}</Banner> : null);
