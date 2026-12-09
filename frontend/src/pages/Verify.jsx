import { useEffect, useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const RESEND_WAIT = 60;

/** Бүртгүүлсний дараа и-мэйлд очсон 6 оронтой кодыг оруулна. */
export default function Verify() {
  const { verify, resend } = useAuth();
  const navigate = useNavigate();
  const { state } = useLocation();
  const email = state?.email;
  const [devCode, setDevCode] = useState(state?.devCode);
  const [code, setCode] = useState("");
  const [error, setError] = useState("");
  const [info, setInfo] = useState(state?.notice || "");
  const [busy, setBusy] = useState(false);
  const [wait, setWait] = useState(RESEND_WAIT);

  useEffect(() => {
    if (wait <= 0) return;
    const id = setTimeout(() => setWait((w) => w - 1), 1000);
    return () => clearTimeout(id);
  }, [wait]);

  if (!email) return <Navigate to="/register" replace />;

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await verify(email, code);
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.detail || "Баталгаажуулахад алдаа гарлаа");
    } finally {
      setBusy(false);
    }
  };

  const again = async () => {
    setError("");
    try {
      const data = await resend(email);
      setDevCode(data.dev_code);
      setInfo("Шинэ код илгээлээ");
      setCode("");
      setWait(RESEND_WAIT);
    } catch (err) {
      setError(err.response?.data?.detail || "Код илгээж чадсангүй");
    }
  };

  return (
    <form className="card auth-form" onSubmit={submit}>
      <h2>И-мэйлээ баталгаажуулах</h2>
      <p className="muted"><strong className="email-target">{email}</strong> хаяг руу 6 оронтой код илгээлээ.</p>
      {devCode && (
        <p className="dev-code">Демо горим: и-мэйл явахгүй тул таны код <strong className="num">{devCode}</strong></p>
      )}
      {error && <p className="error">{error}</p>}
      {info && !error && <p className="ok-text">{info}</p>}
      <input
        className="code-input num"
        inputMode="numeric"
        autoComplete="one-time-code"
        maxLength={6}
        placeholder="••••••"
        value={code}
        onChange={(e) => setCode(e.target.value.replace(/\D/g, ""))}
        autoFocus
      />
      <button className="btn" disabled={busy || code.length !== 6}>{busy ? <span className="btn-spinner" /> : "Баталгаажуулах"}</button>
      <button type="button" className="btn-link" onClick={again} disabled={wait > 0}>
        {wait > 0 ? `Дахин илгээх (${wait}с)` : "Код ирээгүй юу? Дахин илгээх"}
      </button>
      <p className="muted"><Link to="/register">Буцах</Link></p>
    </form>
  );
}
