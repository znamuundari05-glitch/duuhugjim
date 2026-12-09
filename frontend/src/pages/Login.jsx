import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

// Render-ийн үнэгүй сервер удаан ажиллаагүй бол унтдаг. Сэрэхэд нь 50-60 секунд
// болдог тул хүлээлт уртсавал хэрэглэгчид тайлбарлаж, товч үхсэн мэт харагдахаас
// сэргийлнэ.
const WAKE_HINT_AFTER = 4000;

export default function Login() {
  const { login, resend } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [slow, setSlow] = useState(false);
  const timer = useRef(null);

  useEffect(() => () => clearTimeout(timer.current), []);

  const submit = async (e) => {
    e.preventDefault();
    if (busy) return;

    const username = form.username.trim();
    if (!username || !form.password) {
      setError("Нэвтрэх нэр, нууц үгээ бөглөнө үү");
      return;
    }

    setError("");
    setBusy(true);
    setSlow(false);
    timer.current = setTimeout(() => setSlow(true), WAKE_HINT_AFTER);

    try {
      await login(username, form.password);
      navigate("/");
    } catch (err) {
      const data = err.response?.data;

      // Баталгаажуулаагүй бол шинэ код илгээгээд код оруулах хуудас руу шилжүүлнэ
      if (data?.needs_verification) {
        let devCode;
        let notice;
        try {
          devCode = (await resend(data.email)).dev_code;
        } catch (resendErr) {
          // Дахин илгээх хязгаарт тулсан бол /verify дээрээс дахин оролдож болно
          notice = resendErr.response?.data?.detail || "Шинэ код илгээж чадсангүй.";
        }
        navigate("/verify", { state: { email: data.email, devCode, notice } });
        return;
      }

      if (!err.response) {
        setError("Сервертэй холбогдож чадсангүй. Интернэтээ шалгаад дахин оролдоно уу.");
      } else {
        setError(data?.detail || "Нэвтрэхэд алдаа гарлаа");
      }
    } finally {
      clearTimeout(timer.current);
      setSlow(false);
      setBusy(false);
    }
  };

  return (
    <form className="card auth-form" onSubmit={submit}>
      <h2>Нэвтрэх</h2>
      {error && <p className="error">{error}</p>}
      <input
        placeholder="И-мэйл эсвэл нэвтрэх нэр"
        autoComplete="username"
        value={form.username}
        onChange={(e) => setForm({ ...form, username: e.target.value })}
        disabled={busy}
      />
      <input
        type="password"
        placeholder="Нууц үг"
        autoComplete="current-password"
        value={form.password}
        onChange={(e) => setForm({ ...form, password: e.target.value })}
        disabled={busy}
      />
      <button className="btn" disabled={busy}>{busy ? <span className="btn-spinner" /> : "Нэвтрэх"}</button>
      {slow && <p className="muted">Сервер сэрж байна — эхний удаад 1 минут хүртэл болж магадгүй...</p>}
      <p className="muted">Бүртгэлгүй юу? <Link to="/register">Бүртгүүлэх</Link></p>
    </form>
  );
}
