import React from "react";

interface NavItem {
  id: string;
  label: string;
  icon: React.ReactNode;
  badge?: number;
}

interface Props {
  role: string;
  activePage: string;
  onNavigate: (page: string) => void;
  user: { full_name: string; username: string; role: string };
  onLogout: () => void;
}

/* ── SVG Icons (inline, no deps) ───────────────────────────────────────────── */
const icons = {
  overview: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="3" width="7" height="7" /><rect x="14" y="3" width="7" height="7" /><rect x="14" y="14" width="7" height="7" /><rect x="3" y="14" width="7" height="7" />
    </svg>
  ),
  predict: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M22 12h-4l-3 9L9 3l-3 9H2" />
    </svg>
  ),
  models: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 2L2 7l10 5 10-5-10-5z" /><path d="M2 17l10 5 10-5" /><path d="M2 12l10 5 10-5" />
    </svg>
  ),
  features: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <line x1="18" y1="20" x2="18" y2="10" /><line x1="12" y1="20" x2="12" y2="4" /><line x1="6" y1="20" x2="6" y2="14" />
    </svg>
  ),
  dataset: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <ellipse cx="12" cy="5" rx="9" ry="3" /><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3" /><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5" />
    </svg>
  ),
  predictions: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /><polyline points="10 9 9 9 8 9" />
    </svg>
  ),
  users: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" /><circle cx="9" cy="7" r="4" /><path d="M23 21v-2a4 4 0 0 0-3-3.87" /><path d="M16 3.13a4 4 0 0 1 0 7.75" />
    </svg>
  ),
  readings: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" /><polyline points="16 17 21 12 16 7" /><line x1="21" y1="12" x2="9" y2="12" />
    </svg>
  ),
  history: (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" />
    </svg>
  ),
  heart: (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z" />
    </svg>
  ),
  logout: (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" /><polyline points="16 17 21 12 16 7" /><line x1="21" y1="12" x2="9" y2="12" />
    </svg>
  ),
};

const getNavItems = (role: string): NavItem[] => {
  if (role === "admin") {
    return [
      { id: "overview", label: "Overview", icon: icons.overview },
      { id: "predict", label: "Prediction Tool", icon: icons.predict },
      { id: "models", label: "Models", icon: icons.models },
      { id: "features", label: "Features", icon: icons.features },
      { id: "dataset", label: "Dataset", icon: icons.dataset },
      { id: "predictions", label: "Predictions", icon: icons.predictions },
      { id: "users", label: "Users", icon: icons.users },
    ];
  }
  if (role === "doctor") {
    return [
      { id: "predict", label: "New Prediction", icon: icons.predict },
      { id: "history", label: "My History", icon: icons.history },
    ];
  }
  // patient
  return [
    { id: "readings", label: "My Readings", icon: icons.readings },
  ];
};

const roleLabel: Record<string, { text: string; bg: string; color: string }> = {
  admin: { text: "Administrator", bg: "#312e81", color: "#a5b4fc" },
  doctor: { text: "Doctor", bg: "#78350f", color: "#fcd34d" },
  patient: { text: "Patient", bg: "#14532d", color: "#86efac" },
};

const Sidebar: React.FC<Props> = ({ role, activePage, onNavigate, user, onLogout }) => {
  const items = getNavItems(role);
  const rl = roleLabel[role] || roleLabel.patient;

  return (
    <aside style={{
      width: 260,
      minHeight: "100vh",
      background: "linear-gradient(180deg, #0f172a 0%, #1e293b 100%)",
      display: "flex",
      flexDirection: "column",
      flexShrink: 0,
      borderRight: "1px solid #1e293b",
      position: "fixed",
      top: 0,
      left: 0,
      bottom: 0,
      zIndex: 50,
      overflowY: "auto",
    }}>
      {/* Logo / Title */}
      <div style={{
        padding: "24px 20px 20px",
        borderBottom: "1px solid rgba(255,255,255,0.06)",
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div style={{
            width: 42, height: 42, borderRadius: 10,
            background: "linear-gradient(135deg, #2563eb, #7c3aed)",
            display: "flex", alignItems: "center", justifyContent: "center",
            color: "#fff", flexShrink: 0, boxShadow: "0 4px 12px rgba(37,99,235,0.3)",
          }}>
            {icons.heart}
          </div>
          <div>
            <div style={{ color: "#f1f5f9", fontSize: 15, fontWeight: 800, letterSpacing: -0.3, lineHeight: 1.2 }}>
              BC Detection
            </div>
            <div style={{ color: "#64748b", fontSize: 11, marginTop: 2 }}>WDBC · ML System</div>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav style={{ flex: 1, padding: "16px 12px" }}>
        <div style={{
          fontSize: 10, fontWeight: 700, color: "#475569",
          textTransform: "uppercase", letterSpacing: 1,
          padding: "0 8px 8px", marginBottom: 4,
        }}>
          Navigation
        </div>
        {items.map(item => {
          const active = activePage === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onNavigate(item.id)}
              style={{
                width: "100%",
                display: "flex",
                alignItems: "center",
                gap: 12,
                padding: "11px 14px",
                marginBottom: 2,
                borderRadius: 8,
                border: "none",
                cursor: "pointer",
                background: active
                  ? "linear-gradient(135deg, rgba(37,99,235,0.2), rgba(124,58,237,0.15))"
                  : "transparent",
                color: active ? "#93c5fd" : "#94a3b8",
                fontSize: 13,
                fontWeight: active ? 700 : 500,
                textAlign: "left",
                transition: "all 0.15s ease",
                borderLeft: active ? "3px solid #3b82f6" : "3px solid transparent",
              }}
              onMouseEnter={e => {
                if (!active) {
                  (e.currentTarget as HTMLElement).style.background = "rgba(255,255,255,0.04)";
                  (e.currentTarget as HTMLElement).style.color = "#cbd5e1";
                }
              }}
              onMouseLeave={e => {
                if (!active) {
                  (e.currentTarget as HTMLElement).style.background = "transparent";
                  (e.currentTarget as HTMLElement).style.color = "#94a3b8";
                }
              }}
            >
              <span style={{ flexShrink: 0, display: "flex" }}>{item.icon}</span>
              <span>{item.label}</span>
              {item.badge !== undefined && item.badge > 0 && (
                <span style={{
                  marginLeft: "auto", background: "#dc2626", color: "#fff",
                  padding: "1px 7px", borderRadius: 99, fontSize: 10, fontWeight: 700,
                }}>{item.badge}</span>
              )}
            </button>
          );
        })}
      </nav>

      {/* University info */}
      <div style={{
        padding: "12px 20px",
        borderTop: "1px solid rgba(255,255,255,0.06)",
        borderBottom: "1px solid rgba(255,255,255,0.06)",
      }}>
        <div style={{ fontSize: 10, color: "#475569", textTransform: "uppercase", letterSpacing: 0.8, marginBottom: 6 }}>
          Institution
        </div>
        <div style={{ fontSize: 12, color: "#94a3b8", fontWeight: 600 }}>Wenzhou University</div>
        <div style={{ fontSize: 10, color: "#475569", marginTop: 2 }}>School of CS & AI</div>
        <div style={{ fontSize: 10, color: "#475569", marginTop: 1 }}>Student: Enes Dagtasoglu</div>
        <div style={{ fontSize: 10, color: "#475569", marginTop: 1 }}>Advisor: Yi Chen (陈翼)</div>
      </div>

      {/* User card + logout */}
      <div style={{
        padding: "16px 16px 20px",
      }}>
        <div style={{
          background: "rgba(255,255,255,0.04)",
          border: "1px solid rgba(255,255,255,0.06)",
          borderRadius: 10,
          padding: "14px",
        }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 10 }}>
            <div style={{
              width: 36, height: 36, borderRadius: 8,
              background: rl.bg,
              display: "flex", alignItems: "center", justifyContent: "center",
              fontSize: 14, fontWeight: 800, color: rl.color,
            }}>
              {(user.full_name || user.username).charAt(0).toUpperCase()}
            </div>
            <div style={{ flex: 1, overflow: "hidden" }}>
              <div style={{
                fontSize: 13, fontWeight: 700, color: "#e2e8f0",
                overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap",
              }}>
                {user.full_name || user.username}
              </div>
              <div style={{
                fontSize: 11, color: rl.color,
                background: rl.bg, padding: "1px 8px",
                borderRadius: 99, display: "inline-block", fontWeight: 600, marginTop: 2,
              }}>
                {rl.text}
              </div>
            </div>
          </div>
          <button
            onClick={onLogout}
            style={{
              width: "100%",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 8,
              padding: "8px",
              borderRadius: 7,
              border: "1px solid rgba(239,68,68,0.3)",
              background: "rgba(239,68,68,0.08)",
              color: "#f87171",
              fontSize: 12,
              fontWeight: 600,
              cursor: "pointer",
              transition: "all 0.15s ease",
            }}
            onMouseEnter={e => {
              (e.currentTarget as HTMLElement).style.background = "rgba(239,68,68,0.15)";
            }}
            onMouseLeave={e => {
              (e.currentTarget as HTMLElement).style.background = "rgba(239,68,68,0.08)";
            }}
          >
            {icons.logout}
            Sign Out
          </button>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
