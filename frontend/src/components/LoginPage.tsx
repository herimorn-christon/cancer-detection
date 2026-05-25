import React, { useState } from "react";

interface Props {
  onLogin: (token: string, user: { id: number; username: string; role: string; full_name: string }) => void;
}

const API = "http://localhost:5000/api";

const LoginPage: React.FC<Props> = ({ onLogin }) => {
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [confirmPw, setConfirmPw] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const resetFields = () => { setUsername(""); setPassword(""); setFullName(""); setConfirmPw(""); setError(""); };
  const switchMode = (m: "login" | "signup") => { resetFields(); setMode(m); };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (!username.trim() || !password) {
      setError("Please enter both username and password.");
      return;
    }
    if (mode === "signup") {
      if (password.length < 4) { setError("Password must be at least 4 characters."); return; }
      if (password !== confirmPw) { setError("Passwords do not match."); return; }
      if (username.trim().length < 3) { setError("Username must be at least 3 characters."); return; }
    }
    setLoading(true);
    try {
      const url = mode === "login" ? `${API}/auth/login` : `${API}/auth/signup`;
      const body = mode === "login"
        ? { username: username.trim(), password }
        : { username: username.trim(), password, full_name: fullName.trim() || username.trim() };
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || (mode === "login" ? "Login failed." : "Signup failed."));
      onLogin(data.token, data.user);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Connection failed. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(135deg, #0f172a 0%, #1e3a8a 50%, #1d4ed8 100%)",
      display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center",
      fontFamily: "'Inter', 'Segoe UI', system-ui, sans-serif",
      padding: 20,
    }}>
      {/* Decorative circles */}
      <div style={{ position: "fixed", top: -100, right: -100, width: 400, height: 400, borderRadius: "50%", background: "radial-gradient(circle, rgba(37,99,235,0.2) 0%, transparent 70%)", pointerEvents: "none" }} />
      <div style={{ position: "fixed", bottom: -80, left: -80, width: 300, height: 300, borderRadius: "50%", background: "radial-gradient(circle, rgba(124,58,237,0.15) 0%, transparent 70%)", pointerEvents: "none" }} />

      {/* University badge */}
      <div style={{ marginBottom: 32, textAlign: "center", position: "relative" }}>
        <div style={{
          width: 72, height: 72, borderRadius: 20, margin: "0 auto 16px",
          background: "linear-gradient(135deg, rgba(255,255,255,0.15), rgba(255,255,255,0.05))",
          border: "1.5px solid rgba(255,255,255,0.15)",
          display: "flex", alignItems: "center", justifyContent: "center",
        }}>
          <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
          </svg>
        </div>
        <h1 style={{ color: "#fff", fontSize: 26, fontWeight: 800, margin: 0, letterSpacing: -0.5 }}>
          Breast Cancer Detection System
        </h1>
        <p style={{ color: "#93c5fd", fontSize: 13, marginTop: 8 }}>
          Wisconsin Diagnostic Breast Cancer (WDBC) &nbsp;·&nbsp; Machine Learning Classification
        </p>
        <p style={{ color: "#64748b", fontSize: 11, marginTop: 4 }}>
          Wenzhou University &nbsp;·&nbsp; School of Computer Science and AI
        </p>
      </div>

      {/* Auth card */}
      <div style={{
        background: "#fff", borderRadius: 16, padding: "36px 32px",
        width: "100%", maxWidth: 420,
        boxShadow: "0 20px 60px rgba(0,0,0,0.3)",
        position: "relative",
      }}>
        {/* Mode tabs */}
        <div style={{ display: "flex", gap: 4, marginBottom: 24, background: "#f1f5f9", borderRadius: 8, padding: 3 }}>
          <button type="button" onClick={() => switchMode("login")} style={{
            flex: 1, padding: "9px", borderRadius: 6, border: "none", cursor: "pointer", fontWeight: 700, fontSize: 13,
            background: mode === "login" ? "#fff" : "transparent", color: mode === "login" ? "#1d4ed8" : "#64748b",
            boxShadow: mode === "login" ? "0 1px 3px rgba(0,0,0,0.08)" : "none",
          }}>Sign In</button>
          <button type="button" onClick={() => switchMode("signup")} style={{
            flex: 1, padding: "9px", borderRadius: 6, border: "none", cursor: "pointer", fontWeight: 700, fontSize: 13,
            background: mode === "signup" ? "#fff" : "transparent", color: mode === "signup" ? "#16a34a" : "#64748b",
            boxShadow: mode === "signup" ? "0 1px 3px rgba(0,0,0,0.08)" : "none",
          }}>Sign Up</button>
        </div>

        <h2 style={{ margin: "0 0 4px", fontSize: 20, fontWeight: 700, color: "#0f172a" }}>
          {mode === "login" ? "Sign In" : "Create Account"}
        </h2>
        <p style={{ margin: "0 0 24px", fontSize: 13, color: "#64748b" }}>
          {mode === "login" ? "Enter your credentials to access the system" : "Create a patient account to view your assigned readings"}
        </p>

        <form onSubmit={handleSubmit}>
          {mode === "signup" && (
            <div style={{ marginBottom: 16 }}>
              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: 0.5 }}>
                Full Name
              </label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="e.g. Dr. John Smith"
                autoComplete="name"
                style={{
                  width: "100%", padding: "11px 14px", fontSize: 14,
                  border: "1.5px solid #d1d5db", borderRadius: 8,
                  outline: "none", boxSizing: "border-box",
                  background: "#f9fafb", color: "#111827",
                }}
              />
            </div>
          )}

          <div style={{ marginBottom: 16 }}>
            <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: 0.5 }}>
              Username
            </label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder={mode === "signup" ? "Choose a username (min 3 chars)" : "Enter username"}
              autoComplete="username"
              style={{
                width: "100%", padding: "11px 14px", fontSize: 14,
                border: "1.5px solid #d1d5db", borderRadius: 8,
                outline: "none", boxSizing: "border-box",
                background: "#f9fafb", color: "#111827",
              }}
            />
          </div>

          <div style={{ marginBottom: mode === "signup" ? 16 : 20 }}>
            <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: 0.5 }}>
              Password
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={mode === "signup" ? "Choose a password (min 4 chars)" : "Enter password"}
              autoComplete={mode === "signup" ? "new-password" : "current-password"}
              style={{
                width: "100%", padding: "11px 14px", fontSize: 14,
                border: "1.5px solid #d1d5db", borderRadius: 8,
                outline: "none", boxSizing: "border-box",
                background: "#f9fafb", color: "#111827",
              }}
            />
          </div>

          {mode === "signup" && (
            <div style={{ marginBottom: 20 }}>
              <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6, textTransform: "uppercase", letterSpacing: 0.5 }}>
                Confirm Password
              </label>
              <input
                type="password"
                value={confirmPw}
                onChange={(e) => setConfirmPw(e.target.value)}
                placeholder="Re-enter your password"
                autoComplete="new-password"
                style={{
                  width: "100%", padding: "11px 14px", fontSize: 14,
                  border: "1.5px solid #d1d5db", borderRadius: 8,
                  outline: "none", boxSizing: "border-box",
                  background: "#f9fafb", color: "#111827",
                }}
              />
            </div>
          )}

          {error && (
            <div style={{
              background: "#fef2f2", border: "1px solid #fca5a5",
              borderRadius: 8, padding: "10px 14px", marginBottom: 16,
              display: "flex", gap: 8, alignItems: "center",
              color: "#dc2626", fontSize: 13,
            }}>
              <span>⚠️</span> {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            style={{
              width: "100%", padding: "12px",
              background: loading ? "#9ca3af" : mode === "login"
                ? "linear-gradient(135deg, #1d4ed8, #2563eb)"
                : "linear-gradient(135deg, #16a34a, #22c55e)",
              color: "#fff", fontWeight: 700, fontSize: 15,
              border: "none", borderRadius: 10,
              cursor: loading ? "not-allowed" : "pointer",
              boxShadow: loading ? "none" : mode === "login"
                ? "0 4px 14px rgba(37,99,235,0.35)"
                : "0 4px 14px rgba(22,163,74,0.35)",
              display: "flex", alignItems: "center", justifyContent: "center", gap: 8,
            }}
          >
            {loading
              ? (mode === "login" ? "Signing in..." : "Creating account...")
              : (mode === "login" ? "Sign In" : "Create Account")}
          </button>
        </form>

        {/* Switch mode link */}
        <div style={{ textAlign: "center", marginTop: 16, fontSize: 13, color: "#64748b" }}>
          {mode === "login" ? (
            <>Don't have an account?{" "}
              <button type="button" onClick={() => switchMode("signup")} style={{ background: "none", border: "none", color: "#2563eb", fontWeight: 700, cursor: "pointer", fontSize: 13, padding: 0 }}>
                Sign Up
              </button>
            </>
          ) : (
            <>Already have an account?{" "}
              <button type="button" onClick={() => switchMode("login")} style={{ background: "none", border: "none", color: "#2563eb", fontWeight: 700, cursor: "pointer", fontSize: 13, padding: 0 }}>
                Sign In
              </button>
            </>
          )}
        </div>

        {/* Demo accounts — only show on login */}
        {mode === "login" && (
          <div style={{
            marginTop: 20, padding: "14px", borderRadius: 8,
            background: "#f0f9ff", border: "1px solid #bae6fd",
          }}>
            <div style={{ fontSize: 11, fontWeight: 700, color: "#0c4a6e", textTransform: "uppercase", letterSpacing: 0.5, marginBottom: 8 }}>
              Demo Accounts
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
              {[
                { user: "admin", pw: "admin123", role: "Admin", desc: "Full dashboard + management", color: "#1d4ed8", bg: "#dbeafe" },
                { user: "doctor", pw: "doctor123", role: "Doctor", desc: "Enter readings, assign to patients", color: "#b45309", bg: "#fef3c7" },
                { user: "patient1", pw: "patient123", role: "Patient", desc: "View assigned readings", color: "#16a34a", bg: "#dcfce7" },
              ].map(({ user, pw, role, desc, color, bg }) => (
                <div key={user} style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 12 }}>
                  <span style={{
                    background: bg, color,
                    padding: "2px 8px", borderRadius: 99, fontSize: 10, fontWeight: 700, minWidth: 48, textAlign: "center",
                  }}>
                    {role}
                  </span>
                  <code style={{ background: "#e2e8f0", padding: "2px 6px", borderRadius: 4, fontSize: 11 }}>
                    {user}
                  </code>
                  <span style={{ color: "#94a3b8" }}>/</span>
                  <code style={{ background: "#e2e8f0", padding: "2px 6px", borderRadius: 4, fontSize: 11 }}>
                    {pw}
                  </code>
                  <span style={{ color: "#64748b", fontSize: 11 }}>— {desc}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Footer */}
      <p style={{ marginTop: 24, color: "#475569", fontSize: 11, textAlign: "center" }}>
        Enes Dagtasoglu (22511160023) &nbsp;·&nbsp; Advisor: Yi Chen (陈翼) &nbsp;·&nbsp; Wenzhou University 2024
      </p>

      <style>{`
        input:focus { border-color: #2563eb !important; box-shadow: 0 0 0 3px rgba(37,99,235,0.15) !important; background: #fff !important; }
        button:hover:not(:disabled) { filter: brightness(1.05); transform: translateY(-1px); }
      `}</style>
    </div>
  );
};

export default LoginPage;
