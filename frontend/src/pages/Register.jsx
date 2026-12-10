import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const data = await register(form.username, form.email, form.password);
      navigate("/verify", { state: { email: data.email, devCode: data.dev_code } });
    } catch (err) {
      const data = err.response?.data;
      // Бүртгэл үүссэн ч код илгээгдээгүй бол (и-мэйлийн үйлчилгээ унасан)
      // хэрэглэгчийг баталгаажуулах хуудас руу аваачиж, дахин илгээх боломж өгнө.
      if (data?.email) {
        navigate("/verify", { state: { email: data.email, notice: data.detail } });
        return;
      }
      setError(data ? Object.values(data).flat().join(" ") : "Бүртгүүлэхэд алдаа гарлаа");
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card auth-form" onSubmit={submit}>
      <h2>Бүртгүүлэх</h2>
      {error && <p className="error">{error}</p>}
      <input placeholder="Нэвтрэх нэр" autoComplete="username" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} />
      <input type="email" placeholder="И-мэйл хаяг" autoComplete="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
      <input type="password" placeholder="Нууц үг (6+ тэмдэгт)" autoComplete="new-password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
      <button className="btn" disabled={busy}>{busy ? <span className="btn-spinner" /> : "Бүртгүүлэх"}</button>
      <p className="muted">Бүртгэлтэй юу? <Link to="/login">Нэвтрэх</Link></p>
    </form>
  );
}
