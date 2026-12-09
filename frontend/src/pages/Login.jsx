import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login, resend } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    try {
      await login(form.username, form.password);
      navigate("/");
    } catch (err) {
      const data = err.response?.data;
      // Баталгаажуулаагүй бол шинэ код илгээгээд код оруулах хуудас руу шилжүүлнэ
      if (data?.needs_verification) {
        const sent = await resend(data.email).catch(() => ({}));
        navigate("/verify", { state: { email: data.email, devCode: sent.dev_code } });
        return;
      }
      setError(data?.detail || "Нэвтрэхэд алдаа гарлаа");
    }
  };

  return (
    <form className="card auth-form" onSubmit={submit}>
      <h2>Нэвтрэх</h2>
      {error && <p className="error">{error}</p>}
      <input placeholder="И-мэйл эсвэл нэвтрэх нэр" autoComplete="username" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} />
      <input type="password" placeholder="Нууц үг" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
      <button className="btn">Нэвтрэх</button>
      <p className="muted">Бүртгэлгүй юу? <Link to="/register">Бүртгүүлэх</Link></p>
    </form>
  );
}
