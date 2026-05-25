import React from "react";

interface Props {
  title: string;
  description: string;
  user: { full_name: string; username: string; role: string };
}

const TopBar: React.FC<Props> = ({ title, description, user }) => {
  const now = new Date();
  const greeting = now.getHours() < 12 ? "Good morning" : now.getHours() < 18 ? "Good afternoon" : "Good evening";

  return (
    <header style={{
      background: "#fff",
      borderBottom: "1px solid #e2e8f0",
      padding: "18px 32px",
      display: "flex",
      alignItems: "center",
      justifyContent: "space-between",
      position: "sticky",
      top: 0,
      zIndex: 40,
    }}>
      <div>
        <h1 style={{ margin: 0, fontSize: 20, fontWeight: 800, color: "#0f172a", letterSpacing: -0.3 }}>
          {title}
        </h1>
        {description && (
          <p style={{ margin: "4px 0 0", fontSize: 13, color: "#64748b", lineHeight: 1.4 }}>
            {description}
          </p>
        )}
      </div>

      <div style={{ display: "flex", alignItems: "center", gap: 16, flexShrink: 0 }}>
        {/* Greeting */}
        <div style={{ textAlign: "right" }}>
          <div style={{ fontSize: 13, color: "#64748b" }}>
            {greeting}, <span style={{ fontWeight: 700, color: "#334155" }}>{user.full_name || user.username}</span>
          </div>
          <div style={{ fontSize: 11, color: "#94a3b8", marginTop: 1 }}>
            {now.toLocaleDateString("en-US", { weekday: "long", year: "numeric", month: "short", day: "numeric" })}
          </div>
        </div>

        {/* Avatar */}
        <div style={{
          width: 38, height: 38, borderRadius: 10,
          background: user.role === "admin" ? "linear-gradient(135deg, #4f46e5, #7c3aed)"
            : user.role === "doctor" ? "linear-gradient(135deg, #d97706, #f59e0b)"
            : "linear-gradient(135deg, #059669, #10b981)",
          display: "flex", alignItems: "center", justifyContent: "center",
          color: "#fff", fontSize: 15, fontWeight: 800,
          boxShadow: "0 2px 8px rgba(0,0,0,0.1)",
        }}>
          {(user.full_name || user.username).charAt(0).toUpperCase()}
        </div>
      </div>
    </header>
  );
};

export default TopBar;
