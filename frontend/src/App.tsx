import React, { useState, useEffect } from "react";
import Sidebar from "./components/Sidebar";
import TopBar from "./components/TopBar";
import LoginPage from "./components/LoginPage";
import PredictionForm from "./components/PredictionForm";
import AdminDashboard from "./components/AdminDashboard";
import PatientDashboard from "./components/PatientDashboard";

interface User {
  id: number; username: string; role: string; full_name: string;
}

const PAGE_TITLES: Record<string, { title: string; desc: string }> = {
  overview:    { title: "Overview",              desc: "System statistics and best model summary." },
  predict:     { title: "Prediction Tool",       desc: "Enter 30 WDBC biopsy features, assign to a patient, and classify the tumour." },
  models:      { title: "Model Comparison",      desc: "Compare the 5 trained models from the Jupyter notebook." },
  features:    { title: "Feature Importance",     desc: "Random Forest feature importance ranking." },
  dataset:     { title: "Dataset Info",           desc: "Wisconsin Diagnostic Breast Cancer (WDBC) dataset details." },
  predictions: { title: "All Predictions",        desc: "Browse all prediction records across doctors and patients." },
  users:       { title: "User Management",        desc: "View registered users and create new accounts." },
  readings:    { title: "My Readings",            desc: "View your medical readings assigned by your doctor." },
  history:     { title: "Prediction History",     desc: "Your past prediction records." },
};

function App() {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("bc_token"));
  const [user, setUser] = useState<User | null>(() => {
    const raw = localStorage.getItem("bc_user");
    return raw ? JSON.parse(raw) : null;
  });
  const [page, setPage] = useState<string>("predict");

  const handleLogin = (t: string, u: User) => {
    setToken(t); setUser(u);
    localStorage.setItem("bc_token", t);
    localStorage.setItem("bc_user", JSON.stringify(u));
    if (u.role === "admin") setPage("overview");
    else if (u.role === "doctor") setPage("predict");
    else setPage("readings");
  };

  const handleLogout = () => {
    if (token) {
      fetch("http://localhost:5000/api/auth/logout", {
        method: "POST", headers: { Authorization: `Bearer ${token}` },
      }).catch(() => {});
    }
    setToken(null); setUser(null);
    localStorage.removeItem("bc_token");
    localStorage.removeItem("bc_user");
    setPage("predict");
  };

  useEffect(() => {
    if (!token) return;
    fetch("http://localhost:5000/api/auth/me", { headers: { Authorization: `Bearer ${token}` } })
      .then(r => { if (!r.ok) throw new Error(); return r.json(); })
      .then(d => { setUser(d.user); })
      .catch(() => handleLogout());
  }, []);

  if (!token || !user) {
    return <LoginPage onLogin={handleLogin} />;
  }

  const pageInfo = PAGE_TITLES[page] || { title: "Breast Cancer Detection", desc: "" };

  // Render active page content
  const renderContent = () => {
    // Admin pages routed through AdminDashboard with activeTab
    if (user.role === "admin" && ["overview", "models", "features", "dataset", "predictions", "users"].includes(page)) {
      return <AdminDashboard token={token} activeTab={page} />;
    }
    // Prediction tool (admin & doctor)
    if (page === "predict" && (user.role === "doctor" || user.role === "admin")) {
      return <PredictionForm token={token} userRole={user.role} />;
    }
    // Doctor history — reuse PredictionForm with showHistoryDefault
    if (page === "history" && user.role === "doctor") {
      return <PredictionForm token={token} userRole={user.role} showHistoryDefault />;
    }
    // Patient readings
    if (user.role === "patient") {
      return <PatientDashboard token={token} userName={user.full_name} />;
    }
    return null;
  };

  return (
    <div style={{
      display: "flex",
      minHeight: "100vh",
      background: "#f1f5f9",
      fontFamily: "'Inter', 'Segoe UI', system-ui, sans-serif",
    }}>
      <Sidebar
        role={user.role}
        activePage={page}
        onNavigate={setPage}
        user={user}
        onLogout={handleLogout}
      />

      {/* Main content area */}
      <div style={{ flex: 1, marginLeft: 260, display: "flex", flexDirection: "column", minHeight: "100vh" }}>
        <TopBar title={pageInfo.title} description={pageInfo.desc} user={user} />

        <main style={{ flex: 1, padding: "24px 32px 40px" }}>
          {renderContent()}
        </main>

        <footer style={{
          borderTop: "1px solid #e2e8f0",
          padding: "16px 32px",
          textAlign: "center",
          background: "#fff",
        }}>
          <p style={{ margin: 0, color: "#94a3b8", fontSize: 11 }}>
            Breast Cancer Detection System · WDBC Dataset · Wenzhou University · 2024 · For academic purposes only
          </p>
        </footer>
      </div>
    </div>
  );
}

export default App;
