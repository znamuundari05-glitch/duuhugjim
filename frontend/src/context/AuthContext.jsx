import { createContext, useContext, useState } from "react";
import { authApi } from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem("user");
    return saved ? JSON.parse(saved) : null;
  });

  const saveSession = ({ token, user }) => {
    localStorage.setItem("token", token);
    localStorage.setItem("user", JSON.stringify(user));
    setUser(user);
  };

  const login = async (username, password) => saveSession((await authApi.login({ username, password })).data);
  // Бүртгүүлэхэд шууд нэвтрэхгүй — и-мэйлд очсон кодоор verify хийсний дараа нэвтэрнэ
  const register = async (username, email, password) => (await authApi.register({ username, email, password })).data;
  const verify = async (email, code) => saveSession((await authApi.verify({ email, code })).data);
  const resend = async (email) => (await authApi.resend({ email })).data;

  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, register, verify, resend, logout }}>{children}</AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
