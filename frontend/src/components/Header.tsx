import React from "react";

interface Props {
  user?: { id: number; username: string; role: string; full_name: string } | null;
  onLogout?: () => void;
  page?: string;
  onNavigate?: (page: string) => void;
}

const Header: React.FC<Props> = ({ user, onLogout, page, onNavigate }) => {
  return (
    <header style={{ fontFamily: "'Inter', 'Segoe UI', sans-serif" }}>

      {/* University top bar */}
      <div style={{
        background: "#0f172a",
        padding: "8px 32px",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        borderBottom: "1px solid #1e293b",
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div style={{
            width: 32, height: 32, borderRadius: "50%",
            background: "linear-gradient(135deg, #1d4ed8, #7c3aed)",
            display: "flex", alignItems: "center", justifyContent: "center",
          }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>
            </svg>
          </div>
          <div>
            <span style={{ color: "#e2e8f0", fontSize: 13, fontWeight: 600 }}>Wenzhou University</span>
            <span style={{ color: "#64748b", fontSize: 12 }}> · School of Computer Science and Artificial Intelligence</span>
          </div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          {user && user.role === "admin" && onNavigate && (
            <>
              <button onClick={() => onNavigate("predict")} style={{
                background: page === "predict" ? "#2563eb" : "#1e3a8a", color: page === "predict" ? "#fff" : "#93c5fd",
                padding: "3px 12px", borderRadius: 99, fontSize: 11, fontWeight: 600, border: "none", cursor: "pointer",
              }}>Prediction</button>
              <button onClick={() => onNavigate("admin")} style={{
                background: page === "admin" ? "#2563eb" : "#1e3a8a", color: page === "admin" ? "#fff" : "#93c5fd",
                padding: "3px 12px", borderRadius: 99, fontSize: 11, fontWeight: 600, border: "none", cursor: "pointer",
              }}>Admin Dashboard</button>
            </>
          )}
          {user && (
            <span style={{
              background: user.role === "admin" ? "#7c3aed" : user.role === "doctor" ? "#b45309" : "#1e3a8a",
              color: "#e0e7ff", padding: "3px 10px", borderRadius: 99, fontSize: 11, fontWeight: 600,
            }}>
              {user.full_name || user.username} ({user.role.charAt(0).toUpperCase() + user.role.slice(1)})
            </span>
          )}
          {onLogout && (
            <button onClick={onLogout} style={{
              background: "#991b1b", color: "#fca5a5", padding: "3px 10px", borderRadius: 99,
              fontSize: 11, fontWeight: 600, border: "none", cursor: "pointer",
            }}>Logout</button>
          )}
          <span style={{
            background: "#1e3a8a", color: "#93c5fd",
            padding: "3px 10px", borderRadius: 99, fontSize: 11, fontWeight: 600, letterSpacing: 0.5,
          }}>
            Academic Research Project · 2024
          </span>
        </div>
      </div>

      {/* Main header */}
      <div style={{
        background: "linear-gradient(135deg, #0f172a 0%, #1e3a8a 50%, #1d4ed8 100%)",
        padding: "36px 32px 28px",
        position: "relative",
        overflow: "hidden",
      }}>
        {/* Background decorations */}
        <div style={{
          position: "absolute", top: -60, right: -60,
          width: 300, height: 300, borderRadius: "50%",
          background: "radial-gradient(circle, rgba(37,99,235,0.15) 0%, transparent 70%)",
          pointerEvents: "none",
        }}/>
        <div style={{
          position: "absolute", bottom: -40, left: "30%",
          width: 200, height: 200, borderRadius: "50%",
          background: "radial-gradient(circle, rgba(124,58,237,0.1) 0%, transparent 70%)",
          pointerEvents: "none",
        }}/>

        <div style={{ position: "relative", maxWidth: 1100, margin: "0 auto" }}>

          {/* Title row */}
          <div style={{ display: "flex", alignItems: "flex-start", gap: 20, marginBottom: 24 }}>

            {/* Icon */}
            <div style={{
              width: 64, height: 64, borderRadius: 16, flexShrink: 0,
              background: "linear-gradient(135deg, rgba(255,255,255,0.15), rgba(255,255,255,0.05))",
              border: "1.5px solid rgba(255,255,255,0.15)",
              display: "flex", alignItems: "center", justifyContent: "center",
            }}>
              <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
              </svg>
            </div>

            {/* Title */}
            <div style={{ flex: 1 }}>
              <h1 style={{
                margin: 0, color: "#fff", fontSize: 28, fontWeight: 800, lineHeight: 1.1,
                letterSpacing: -0.5,
              }}>
                Breast Cancer Detection System
              </h1>
              <p style={{ margin: "8px 0 0", color: "#93c5fd", fontSize: 14, lineHeight: 1.5 }}>
                Machine Learning Classification using the{" "}
                <span style={{
                  background: "rgba(255,255,255,0.1)", padding: "2px 8px",
                  borderRadius: 4, fontWeight: 600,
                }}>Wisconsin Diagnostic Breast Cancer (WDBC)</span>{" "}
                dataset — 30 Fine Needle Aspiration biopsy features
              </p>
            </div>

            {/* Student info card */}
            <div style={{
              background: "rgba(255,255,255,0.07)",
              border: "1px solid rgba(255,255,255,0.12)",
              borderRadius: 12, padding: "14px 18px",
              minWidth: 210, flexShrink: 0,
            }}>
              <div style={{ fontSize: 10, color: "#94a3b8", textTransform: "uppercase", letterSpacing: 0.8, marginBottom: 10 }}>
                Student Info
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                {[
                  { label: "Student", value: "Enes Dagtasoglu" },
                  { label: "ID", value: "22511160023" },
                  { label: "Advisor", value: "Yi Chen (陈翼)" },
                ].map(({ label, value }) => (
                  <div key={label} style={{ display: "flex", gap: 8, alignItems: "baseline" }}>
                    <span style={{ fontSize: 10, color: "#94a3b8", width: 50, flexShrink: 0 }}>{label}</span>
                    <span style={{ fontSize: 12, color: "#e2e8f0", fontWeight: 600 }}>{value}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Stats row */}
          <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
            {[
              { icon: "🧬", value: "569", label: "WDBC Samples", sub: "212 Malignant • 357 Benign" },
              { icon: "📊", value: "30", label: "FNA Features", sub: "Mean • SE • Worst" },
              { icon: "🤖", value: "5", label: "Models Trained", sub: "LR • SVM • DT • RF • KNN" },
              { icon: "🎯", value: "~97%", label: "Best Accuracy", sub: "Logistic Regression (LR)" },
            ].map(({ icon, value, label, sub }) => (
              <div key={label} style={{
                background: "rgba(255,255,255,0.07)",
                border: "1px solid rgba(255,255,255,0.1)",
                borderRadius: 10, padding: "12px 16px",
                flex: "1 1 180px",
                display: "flex", alignItems: "center", gap: 12,
              }}>
                <span style={{ fontSize: 22 }}>{icon}</span>
                <div>
                  <div style={{ color: "#fff", fontSize: 20, fontWeight: 800, lineHeight: 1 }}>{value}</div>
                  <div style={{ color: "#93c5fd", fontSize: 12, fontWeight: 600, marginTop: 2 }}>{label}</div>
                  <div style={{ color: "#64748b", fontSize: 10, marginTop: 2 }}>{sub}</div>
                </div>
              </div>
            ))}
          </div>

          {/* Workflow strip */}
          <div style={{
            marginTop: 20,
            background: "rgba(255,255,255,0.04)",
            border: "1px solid rgba(255,255,255,0.08)",
            borderRadius: 10, padding: "12px 20px",
            display: "flex", alignItems: "center", gap: 6, flexWrap: "wrap",
          }}>
            <span style={{ fontSize: 10, color: "#94a3b8", textTransform: "uppercase", letterSpacing: 0.8, marginRight: 6 }}>
              Workflow:
            </span>
            {[
              "FNA Biopsy",
              "30 Nucleus Measurements",
              "StandardScaler",
              "Logistic Regression",
            ].map((step, i, arr) => (
              <React.Fragment key={step}>
                <span style={{
                  background: "rgba(37,99,235,0.2)", color: "#93c5fd",
                  padding: "4px 10px", borderRadius: 6, fontSize: 11, fontWeight: 600,
                }}>
                  {step}
                </span>
                {i < arr.length - 1 && (
                  <span style={{ color: "#475569", fontSize: 12 }}>→</span>
                )}
              </React.Fragment>
            ))}
            <span style={{ color: "#475569", fontSize: 12 }}>→</span>
            <span style={{
              padding: "4px 10px", borderRadius: 6, fontSize: 11, fontWeight: 700,
              background: "rgba(220,38,38,0.2)", color: "#fca5a5",
            }}>⚠ Malignant</span>
            <span style={{ color: "#475569", fontSize: 12 }}>/</span>
            <span style={{
              padding: "4px 10px", borderRadius: 6, fontSize: 11, fontWeight: 700,
              background: "rgba(22,163,74,0.2)", color: "#86efac",
            }}>✓ Benign</span>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
