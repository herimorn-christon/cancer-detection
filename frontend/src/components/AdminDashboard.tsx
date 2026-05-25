import React, { useState, useEffect } from "react";

const API = "http://localhost:5000/api";

interface Props { token: string; activeTab?: string; }

interface Stats { total_predictions: number; total_users: number; total_doctors: number; total_patients: number; malignant_predictions: number; benign_predictions: number; avg_confidence: number; }
interface Model { name: string; type: string; params: string; accuracy: number; precision: number; recall: number; f1_score: number; roc_auc: number; cv_accuracy_mean: number; cv_accuracy_std: number; description: string; is_best: boolean; }
interface FeatImp { name: string; importance: number; }
interface Prediction { id: number; prediction: string; confidence: number; prob_malignant: number; prob_benign: number; created_at: string; doctor_name: string; assigned_patient: string; patient_name?: string; notes?: string; }
interface User { id: number; username: string; role: string; full_name: string; created_at: string; predictions_made: number; readings_received: number; }
interface DatasetInfo { name: string; total_samples: number; n_features: number; n_malignant: number; n_benign: number; split: { train: number; validation: number; test: number; ratio: string; strategy: string }; preprocessing: string; feature_groups: { name: string; indices: string; count: number }[]; evaluation_metrics: string[]; cross_validation: string; hyperparameter_tuning: string; explainability: string; }

const TAB_MAP: Record<string, string> = { overview: "Overview", models: "Models", features: "Features", dataset: "Dataset", predictions: "Predictions", users: "Users" };

const AdminDashboard: React.FC<Props> = ({ token, activeTab }) => {
  const tab = TAB_MAP[activeTab || "overview"] || "Overview";
  const [stats, setStats] = useState<Stats | null>(null);
  const [models, setModels] = useState<Model[]>([]);
  const [featImp, setFeatImp] = useState<{ model: string; features: FeatImp[] }>({ model: "", features: [] });
  const [dataset, setDataset] = useState<DatasetInfo | null>(null);
  const [preds, setPreds] = useState<{ predictions: Prediction[]; total: number }>({ predictions: [], total: 0 });
  const [users, setUsers] = useState<User[]>([]);
  const [regForm, setRegForm] = useState({ username: "", password: "", role: "patient", full_name: "" });
  const [regMsg, setRegMsg] = useState<string | null>(null);

  const h = { Authorization: `Bearer ${token}` };

  useEffect(() => {
    const f = (url: string) => fetch(`${API}${url}`, { headers: h }).then(r => r.json());
    f("/admin/stats").then(setStats).catch(() => {});
    f("/admin/model-comparison").then(d => setModels(d.models || [])).catch(() => {});
    f("/admin/feature-importance").then(setFeatImp).catch(() => {});
    f("/admin/dataset-info").then(setDataset).catch(() => {});
    f("/admin/predictions").then(setPreds).catch(() => {});
    f("/admin/users").then(d => setUsers(d.users || [])).catch(() => {});
  }, [token]);

  const registerUser = async (e: React.FormEvent) => {
    e.preventDefault(); setRegMsg(null);
    try {
      const res = await fetch(`${API}/auth/register`, {
        method: "POST", headers: { "Content-Type": "application/json", ...h },
        body: JSON.stringify(regForm),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error);
      setRegMsg(`✓ ${data.message}`);
      setRegForm({ username: "", password: "", role: "patient", full_name: "" });
      fetch(`${API}/admin/users`, { headers: h }).then(r => r.json()).then(d => setUsers(d.users || []));
    } catch (err) { setRegMsg(`✗ ${err instanceof Error ? err.message : "Failed"}`); }
  };

  return (
    <div>
      {tab === "Overview" && <OverviewTab stats={stats} models={models} />}
      {tab === "Models" && <ModelsTab models={models} />}
      {tab === "Features" && <FeaturesTab data={featImp} />}
      {tab === "Dataset" && <DatasetTab data={dataset} />}
      {tab === "Predictions" && <PredictionsTab data={preds} />}
      {tab === "Users" && <UsersTab users={users} regForm={regForm} setRegForm={setRegForm} registerUser={registerUser} regMsg={regMsg} />}
    </div>
  );
};

/* ── Overview Tab ──────────────────────────────────────────────────────────── */
const OverviewTab: React.FC<{ stats: Stats | null; models: Model[] }> = ({ stats, models }) => {
  if (!stats) return <Loading />;
  const cards = [
    { icon: "📊", label: "Total Predictions", value: stats.total_predictions, color: "#2563eb" },
    { icon: "👥", label: "Total Users", value: stats.total_users, color: "#7c3aed" },
    { icon: "🩺", label: "Doctors", value: stats.total_doctors, color: "#0ea5e9" },
    { icon: "🧑", label: "Patients", value: stats.total_patients, color: "#8b5cf6" },
    { icon: "⚠️", label: "Malignant", value: stats.malignant_predictions, color: "#dc2626" },
    { icon: "✅", label: "Benign", value: stats.benign_predictions, color: "#16a34a" },
    { icon: "🎯", label: "Avg Confidence", value: `${stats.avg_confidence.toFixed(1)}%`, color: "#f59e0b" },
  ];
  const best = models.find(m => m.is_best);
  return (
    <div>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(200px, 1fr))", gap: 16, marginBottom: 28 }}>
        {cards.map(c => (
          <div key={c.label} style={{ background: "#fff", border: "1px solid #e2e8f0", borderRadius: 12, padding: "20px", boxShadow: "0 1px 4px rgba(0,0,0,0.04)" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
              <span style={{ fontSize: 11, fontWeight: 700, color: "#94a3b8", textTransform: "uppercase", letterSpacing: 0.5 }}>{c.label}</span>
              <span style={{ fontSize: 20 }}>{c.icon}</span>
            </div>
            <div style={{ fontSize: 28, fontWeight: 800, color: c.color }}>{c.value}</div>
          </div>
        ))}
      </div>
      {best && (
        <div style={{ background: "#eff6ff", border: "1.5px solid #bfdbfe", borderRadius: 12, padding: "20px 24px" }}>
          <div style={{ fontSize: 11, fontWeight: 700, color: "#1d4ed8", textTransform: "uppercase", letterSpacing: 0.8, marginBottom: 8 }}>
            🏆 Best Model — {best.name} (best_breast_cancer_model.pkl)
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 20, fontSize: 13, color: "#1e3a8a" }}>
            <span>Accuracy: <strong>{(best.accuracy * 100).toFixed(2)}%</strong></span>
            <span>Precision: <strong>{(best.precision * 100).toFixed(2)}%</strong></span>
            <span>Recall: <strong>{(best.recall * 100).toFixed(2)}%</strong></span>
            <span>F1: <strong>{(best.f1_score * 100).toFixed(2)}%</strong></span>
            <span>ROC-AUC: <strong>{(best.roc_auc * 100).toFixed(2)}%</strong></span>
            <span>CV: <strong>{(best.cv_accuracy_mean * 100).toFixed(2)}% ± {(best.cv_accuracy_std * 100).toFixed(2)}%</strong></span>
          </div>
          <div style={{ marginTop: 8, fontSize: 12, color: "#475569" }}>{best.description}</div>
        </div>
      )}
    </div>
  );
};

/* ── Models Tab ────────────────────────────────────────────────────────────── */
const ModelsTab: React.FC<{ models: Model[] }> = ({ models }) => {
  if (!models.length) return <Loading />;
  const metrics = ["accuracy", "precision", "recall", "f1_score", "roc_auc"] as const;
  return (
    <div>
      <SectionTitle>Notebook Model Comparison — 5 Models Trained</SectionTitle>
      <div style={{ overflowX: "auto", border: "1px solid #e2e8f0", borderRadius: 12 }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
          <thead>
            <tr style={{ background: "#f8fafc" }}>
              <th style={th}>Model</th><th style={th}>Type</th>
              {metrics.map(m => <th key={m} style={{ ...th, textAlign: "right" }}>{m.replace("_", " ").replace(/\b\w/g, c => c.toUpperCase())}</th>)}
              <th style={{ ...th, textAlign: "right" }}>CV Mean ± Std</th>
            </tr>
          </thead>
          <tbody>
            {models.map((m, i) => (
              <tr key={m.name} style={{ background: m.is_best ? "#eff6ff" : i % 2 === 0 ? "#fff" : "#f8fafc", borderBottom: "1px solid #f1f5f9" }}>
                <td style={{ ...td, fontWeight: 700 }}>
                  {m.is_best && <span style={{ background: "#dbeafe", color: "#1d4ed8", padding: "2px 8px", borderRadius: 99, fontSize: 10, fontWeight: 700, marginRight: 6 }}>BEST</span>}
                  {m.name}
                </td>
                <td style={{ ...td, color: "#64748b" }}>{m.type}</td>
                {metrics.map(k => (
                  <td key={k} style={{ ...td, textAlign: "right", fontFamily: "monospace", fontWeight: m.is_best ? 700 : 400 }}>
                    {(m[k] * 100).toFixed(2)}%
                  </td>
                ))}
                <td style={{ ...td, textAlign: "right", fontFamily: "monospace" }}>
                  {(m.cv_accuracy_mean * 100).toFixed(2)}% ± {(m.cv_accuracy_std * 100).toFixed(2)}%
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {/* Model details */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(320px, 1fr))", gap: 14, marginTop: 20 }}>
        {models.map(m => (
          <div key={m.name} style={{ background: m.is_best ? "#eff6ff" : "#fff", border: `1.5px solid ${m.is_best ? "#bfdbfe" : "#e2e8f0"}`, borderRadius: 10, padding: "16px 18px" }}>
            <div style={{ fontWeight: 700, fontSize: 14, color: "#0f172a", marginBottom: 4 }}>{m.name}</div>
            <div style={{ fontSize: 11, color: "#94a3b8", fontFamily: "monospace", marginBottom: 8 }}>{m.params}</div>
            <div style={{ fontSize: 12, color: "#475569", lineHeight: 1.6 }}>{m.description}</div>
          </div>
        ))}
      </div>
    </div>
  );
};

/* ── Features Tab ──────────────────────────────────────────────────────────── */
const FeaturesTab: React.FC<{ data: { model: string; features: FeatImp[] } }> = ({ data }) => {
  if (!data.features.length) return <Loading />;
  const maxImp = Math.max(...data.features.map(f => f.importance));
  return (
    <div>
      <SectionTitle>Feature Importance — {data.model}</SectionTitle>
      <div style={{ background: "#fff", border: "1px solid #e2e8f0", borderRadius: 12, padding: 20 }}>
        {data.features.map((f, i) => (
          <div key={f.name} style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 10 }}>
            <span style={{ width: 24, textAlign: "right", fontSize: 11, color: "#94a3b8", fontWeight: 700 }}>{i + 1}</span>
            <span style={{ width: 200, fontSize: 13, fontWeight: 600, color: "#0f172a", flexShrink: 0 }}>{f.name}</span>
            <div style={{ flex: 1, height: 22, background: "#f1f5f9", borderRadius: 6, overflow: "hidden", position: "relative" }}>
              <div style={{
                height: "100%", borderRadius: 6, width: `${(f.importance / maxImp) * 100}%`,
                background: i < 3 ? "linear-gradient(90deg, #dc2626, #ef4444)" : i < 7 ? "linear-gradient(90deg, #f59e0b, #fbbf24)" : "linear-gradient(90deg, #2563eb, #3b82f6)",
                transition: "width 0.8s ease",
              }} />
            </div>
            <span style={{ width: 60, textAlign: "right", fontSize: 12, fontWeight: 700, fontFamily: "monospace", color: "#475569" }}>
              {(f.importance * 100).toFixed(2)}%
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};

/* ── Dataset Tab ───────────────────────────────────────────────────────────── */
const DatasetTab: React.FC<{ data: DatasetInfo | null }> = ({ data }) => {
  if (!data) return <Loading />;
  return (
    <div>
      <SectionTitle>{data.name}</SectionTitle>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: 16 }}>
        <Card title="Dataset Overview">
          <Row label="Total Samples" value={data.total_samples} />
          <Row label="Features" value={data.n_features} />
          <Row label="Malignant (0)" value={data.n_malignant} />
          <Row label="Benign (1)" value={data.n_benign} />
        </Card>
        <Card title="Train / Val / Test Split">
          <Row label="Ratio" value={data.split.ratio} />
          <Row label="Train" value={data.split.train} />
          <Row label="Validation" value={data.split.validation} />
          <Row label="Test" value={data.split.test} />
          <Row label="Strategy" value={data.split.strategy} />
        </Card>
        <Card title="Methodology">
          <Row label="Preprocessing" value={data.preprocessing} />
          <Row label="Cross Validation" value={data.cross_validation} />
          <Row label="Tuning" value={data.hyperparameter_tuning} />
          <Row label="Explainability" value={data.explainability} />
        </Card>
        <Card title="Feature Groups">
          {data.feature_groups.map(g => (
            <Row key={g.name} label={g.name} value={`${g.count} features (${g.indices})`} />
          ))}
        </Card>
        <Card title="Evaluation Metrics">
          <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginTop: 4 }}>
            {data.evaluation_metrics.map(m => (
              <span key={m} style={{ background: "#eff6ff", color: "#1d4ed8", padding: "4px 10px", borderRadius: 6, fontSize: 12, fontWeight: 600 }}>{m}</span>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
};

/* ── Predictions Tab ───────────────────────────────────────────────────────── */
const PredictionsTab: React.FC<{ data: { predictions: Prediction[]; total: number } }> = ({ data }) => (
  <div>
    <SectionTitle>All Predictions ({data.total} total)</SectionTitle>
    {data.predictions.length === 0 ? (
      <p style={{ color: "#64748b", fontSize: 13, textAlign: "center", padding: 40 }}>No predictions recorded yet.</p>
    ) : (
      <div style={{ overflowX: "auto", border: "1px solid #e2e8f0", borderRadius: 12 }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
          <thead>
            <tr style={{ background: "#f8fafc" }}>
              {["#", "Doctor", "Patient", "Prediction", "Confidence", "P(Mal)", "P(Ben)", "Notes", "Date"].map(h => (
                <th key={h} style={th}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.predictions.map((p, i) => (
              <tr key={p.id} style={{ background: i % 2 === 0 ? "#fff" : "#f8fafc", borderBottom: "1px solid #f1f5f9" }}>
                <td style={{ ...td, color: "#94a3b8" }}>{i + 1}</td>
                <td style={{ ...td, fontWeight: 600 }}>{p.doctor_name}</td>
                <td style={td}>{p.assigned_patient || p.patient_name || "Unassigned"}</td>
                <td style={td}>
                  <span style={{ padding: "2px 10px", borderRadius: 99, fontSize: 11, fontWeight: 700, background: p.prediction === "Malignant" ? "#fee2e2" : "#dcfce7", color: p.prediction === "Malignant" ? "#dc2626" : "#16a34a" }}>{p.prediction}</span>
                </td>
                <td style={{ ...td, fontWeight: 600 }}>{p.confidence.toFixed(1)}%</td>
                <td style={{ ...td, color: "#dc2626" }}>{p.prob_malignant.toFixed(1)}%</td>
                <td style={{ ...td, color: "#16a34a" }}>{p.prob_benign.toFixed(1)}%</td>
                <td style={{ ...td, color: "#64748b", maxWidth: 120, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{p.notes || "—"}</td>
                <td style={{ ...td, color: "#64748b" }}>{new Date(p.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )}
  </div>
);

/* ── Users Tab ─────────────────────────────────────────────────────────────── */
const UsersTab: React.FC<{
  users: User[];
  regForm: { username: string; password: string; role: string; full_name: string };
  setRegForm: React.Dispatch<React.SetStateAction<{ username: string; password: string; role: string; full_name: string }>>;
  registerUser: (e: React.FormEvent) => void;
  regMsg: string | null;
}> = ({ users, regForm, setRegForm, registerUser, regMsg }) => (
  <div>
    <SectionTitle>Registered Users</SectionTitle>
    <div style={{ overflowX: "auto", border: "1px solid #e2e8f0", borderRadius: 12, marginBottom: 24 }}>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
        <thead>
          <tr style={{ background: "#f8fafc" }}>
            {["#", "Username", "Full Name", "Role", "Made", "Received", "Joined"].map(h => (
              <th key={h} style={th}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {users.map((u, i) => {
            const roleColors: Record<string,{bg:string;fg:string}> = { admin:{bg:"#dbeafe",fg:"#1d4ed8"}, doctor:{bg:"#fef3c7",fg:"#b45309"}, patient:{bg:"#dcfce7",fg:"#16a34a"} };
            const rc = roleColors[u.role] || roleColors.patient;
            return (
            <tr key={u.id} style={{ background: i % 2 === 0 ? "#fff" : "#f8fafc", borderBottom: "1px solid #f1f5f9" }}>
              <td style={{ ...td, color: "#94a3b8" }}>{i + 1}</td>
              <td style={{ ...td, fontWeight: 600 }}>{u.username}</td>
              <td style={td}>{u.full_name || "—"}</td>
              <td style={td}>
                <span style={{ padding: "2px 10px", borderRadius: 99, fontSize: 11, fontWeight: 700, background: rc.bg, color: rc.fg }}>
                  {u.role.charAt(0).toUpperCase() + u.role.slice(1)}
                </span>
              </td>
              <td style={{ ...td, fontWeight: 600 }}>{u.predictions_made}</td>
              <td style={{ ...td, fontWeight: 600 }}>{u.readings_received}</td>
              <td style={{ ...td, color: "#64748b" }}>{new Date(u.created_at).toLocaleString()}</td>
            </tr>
            );
          })}
        </tbody>
      </table>
    </div>

    {/* Register form */}
    <div style={{ background: "#fff", border: "1.5px solid #e2e8f0", borderRadius: 12, padding: "20px 24px", maxWidth: 500 }}>
      <div style={{ fontSize: 14, fontWeight: 700, color: "#0f172a", marginBottom: 16 }}>Register New User</div>
      <form onSubmit={registerUser}>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 12 }}>
          <Input label="Username" value={regForm.username} onChange={v => setRegForm(p => ({ ...p, username: v }))} />
          <Input label="Password" value={regForm.password} onChange={v => setRegForm(p => ({ ...p, password: v }))} />
          <Input label="Full Name" value={regForm.full_name} onChange={v => setRegForm(p => ({ ...p, full_name: v }))} />
          <div>
            <label style={lbl}>Role</label>
            <select value={regForm.role} onChange={e => setRegForm(p => ({ ...p, role: e.target.value }))} style={{ width: "100%", padding: "9px 10px", fontSize: 13, border: "1.5px solid #d1d5db", borderRadius: 7, background: "#f9fafb", color: "#111827", boxSizing: "border-box" }}>
              <option value="patient">Patient</option>
              <option value="doctor">Doctor</option>
              <option value="admin">Admin</option>
            </select>
          </div>
        </div>
        {regMsg && <div style={{ fontSize: 13, marginBottom: 10, color: regMsg.startsWith("✓") ? "#16a34a" : "#dc2626", fontWeight: 600 }}>{regMsg}</div>}
        <button type="submit" style={{ padding: "10px 24px", background: "#1d4ed8", color: "#fff", border: "none", borderRadius: 8, fontWeight: 600, fontSize: 13, cursor: "pointer" }}>
          + Register User
        </button>
      </form>
    </div>
  </div>
);

/* ── Small shared components ───────────────────────────────────────────────── */
const Loading = () => <div style={{ textAlign: "center", padding: 60, color: "#94a3b8", fontSize: 14 }}>⏳ Loading data from backend...</div>;
const SectionTitle: React.FC<{ children: React.ReactNode }> = ({ children }) => <h3 style={{ margin: "0 0 16px", fontSize: 16, fontWeight: 700, color: "#0f172a" }}>{children}</h3>;
const Card: React.FC<{ title: string; children: React.ReactNode }> = ({ title, children }) => (
  <div style={{ background: "#fff", border: "1px solid #e2e8f0", borderRadius: 12, padding: "18px 20px" }}>
    <div style={{ fontSize: 12, fontWeight: 700, color: "#1d4ed8", textTransform: "uppercase", letterSpacing: 0.5, marginBottom: 12 }}>{title}</div>
    {children}
  </div>
);
const Row: React.FC<{ label: string; value: string | number }> = ({ label, value }) => (
  <div style={{ display: "flex", justifyContent: "space-between", padding: "5px 0", borderBottom: "1px solid #f1f5f9", fontSize: 13 }}>
    <span style={{ color: "#64748b" }}>{label}</span>
    <span style={{ fontWeight: 600, color: "#0f172a" }}>{value}</span>
  </div>
);
const Input: React.FC<{ label: string; value: string; onChange: (v: string) => void }> = ({ label, value, onChange }) => (
  <div>
    <label style={lbl}>{label}</label>
    <input type="text" value={value} onChange={e => onChange(e.target.value)} style={{ width: "100%", padding: "9px 10px", fontSize: 13, border: "1.5px solid #d1d5db", borderRadius: 7, outline: "none", background: "#f9fafb", color: "#111827", boxSizing: "border-box" }} />
  </div>
);

interface FeatImp { name: string; importance: number; }

const th: React.CSSProperties = { padding: "10px 14px", textAlign: "left", fontWeight: 700, color: "#475569", fontSize: 11, borderBottom: "1px solid #e2e8f0", textTransform: "uppercase", letterSpacing: 0.5 };
const td: React.CSSProperties = { padding: "9px 14px" };
const lbl: React.CSSProperties = { display: "block", fontSize: 11, fontWeight: 700, color: "#374151", marginBottom: 4, textTransform: "uppercase", letterSpacing: 0.5 };

export default AdminDashboard;
