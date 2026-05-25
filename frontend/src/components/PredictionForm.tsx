import React, { useState, useCallback, useEffect } from "react";

// ── Types ─────────────────────────────────────────────────────────────────────
interface FeatureMeta {
  index: number; name: string; min: number; max: number;
  benign_avg: number; malignant_avg: number; pop_mean: number;
}
interface FeatureAnalysis {
  name: string; value: number; z_score: number; status: "high" | "low" | "normal";
}
interface PredictionResult {
  prediction: "Malignant" | "Benign"; prediction_code: number; confidence: number;
  probability_malignant: number; probability_benign: number;
  feature_analysis: FeatureAnalysis[];
  model_name?: string; model_file?: string;
}
interface PredictionHistory {
  id: number; prediction: string; confidence: number; prob_malignant: number;
  prob_benign: number; created_at: string; patient_name?: string; assigned_patient?: string; notes?: string;
}
interface Patient {
  id: number; username: string; full_name: string; created_at: string;
}
interface ModelInfo {
  model_type: string; n_features: number; n_samples: number;
  n_malignant: number; n_benign: number; dataset: string;
  student: string; advisor: string; university: string;
}

const API = "http://localhost:5000/api";

const GROUP_DEFS = [
  { key:"mean",  label:"Mean Features",  subtitle:"Average values of 10 cell nucleus properties",      range:[0,9],   symbol:"μ", accent:"#2563eb", light:"#eff6ff", border:"#bfdbfe", headBg:"#1d4ed8" },
  { key:"error", label:"Standard Error",  subtitle:"Standard error (SE) of nucleus measurements",       range:[10,19], symbol:"σ", accent:"#7c3aed", light:"#f5f3ff", border:"#ddd6fe", headBg:"#6d28d9" },
  { key:"worst", label:"Worst Features", subtitle:"Largest (most extreme) values — most significant",  range:[20,29], symbol:"W", accent:"#dc2626", light:"#fff1f2", border:"#fecdd3", headBg:"#b91c1c" },
];

const fmtName = (n: string) => n.replace(/^mean /,"").replace(/ error$/," SE").replace(/^worst /,"").replace(/\b\w/g,c=>c.toUpperCase());

interface Props { token: string; userRole?: string; showHistoryDefault?: boolean; }

const PredictionForm: React.FC<Props> = ({ token, userRole, showHistoryDefault }) => {
  const [features, setFeatures] = useState<FeatureMeta[]>([]);
  const [modelInfo, setModelInfo] = useState<ModelInfo | null>(null);
  const [vals, setVals] = useState<Record<string,string>>({});
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [fetching, setFetching] = useState(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [history, setHistory] = useState<PredictionHistory[]>([]);
  const [showHistory, setShowHistory] = useState(!!showHistoryDefault);
  const [patients, setPatients] = useState<Patient[]>([]);
  const [selectedPatientId, setSelectedPatientId] = useState<string>("");
  const [patientName, setPatientName] = useState("");
  const [notes, setNotes] = useState("");

  const isDoctor = userRole === "doctor" || userRole === "admin";
  const authHeaders = { Authorization: `Bearer ${token}` };

  // Fetch features + model info + patients list on mount
  useEffect(() => {
    let cancelled = false;
    const load = async () => {
      setFetching(true);
      try {
        const fetches: Promise<Response>[] = [
          fetch(`${API}/features`, { headers: authHeaders }),
          fetch(`${API}/model-info`, { headers: authHeaders }),
        ];
        if (isDoctor) fetches.push(fetch(`${API}/patients`, { headers: authHeaders }));
        const responses = await Promise.all(fetches);
        if (!responses[0].ok || !responses[1].ok) throw new Error("Failed to load data from backend.");
        const featData = await responses[0].json();
        const infoData = await responses[1].json();
        if (cancelled) return;
        const feats: FeatureMeta[] = featData.features;
        setFeatures(feats);
        setModelInfo(infoData);
        const empty: Record<string,string> = {};
        feats.forEach(f => { empty[f.name] = ""; });
        setVals(empty);
        if (isDoctor && responses[2]?.ok) {
          const patData = await responses[2].json();
          setPatients(patData.patients || []);
        }
      } catch {
        if (!cancelled) setErrorMsg("Cannot connect to backend. Make sure the Flask server is running on port 5000.");
      } finally {
        if (!cancelled) setFetching(false);
      }
    };
    load();
    return () => { cancelled = true; };
  }, [token]);

  // Auto-load history when showHistoryDefault is set (doctor "My History" page)
  useEffect(() => {
    if (showHistoryDefault && !fetching && features.length) loadHistory();
  }, [fetching, features.length, showHistoryDefault]);

  const filledCount = features.filter(f => vals[f.name]?.trim() !== "").length;

  const refill = useCallback((type: "benign"|"malignant") => {
    const next: Record<string,string> = {};
    features.forEach(f => { next[f.name] = String(type === "benign" ? f.benign_avg : f.malignant_avg); });
    setVals(next); setResult(null); setErrorMsg(null);
  }, [features]);

  const clearAll = useCallback(() => {
    const empty: Record<string,string> = {};
    features.forEach(f => { empty[f.name] = ""; });
    setVals(empty); setResult(null); setErrorMsg(null);
  }, [features]);

  const loadHistory = async () => {
    try {
      const url = isDoctor ? `${API}/doctor/predictions` : `${API}/my-readings`;
      const res = await fetch(url, { headers: authHeaders });
      const data = await res.json();
      setHistory(data.predictions || data.readings || []);
      setShowHistory(true);
    } catch { setHistory([]); }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault(); setErrorMsg(null);
    const missing = features.filter(f => vals[f.name]?.trim() === "");
    if (missing.length) { setErrorMsg(`${missing.length} field(s) empty. Fill all ${features.length} or use Refill.`); return; }
    const arr = features.map(f => parseFloat(vals[f.name]));
    if (arr.some(isNaN)) { setErrorMsg("All values must be valid numbers."); return; }
    setLoading(true);
    try {
      const payload: any = { features: arr };
      if (isDoctor) {
        if (selectedPatientId) payload.patient_id = parseInt(selectedPatientId);
        if (patientName) payload.patient_name = patientName;
        if (notes) payload.notes = notes;
      }
      const res = await fetch(`${API}/predict`, {
        method: "POST", headers: { "Content-Type": "application/json", ...authHeaders },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Prediction failed.");
      setResult(data);
      setTimeout(() => document.getElementById("result-section")?.scrollIntoView({ behavior: "smooth" }), 100);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Error. Is the backend running?");
    } finally { setLoading(false); }
  };

  // Build groups dynamically from features
  const groups = GROUP_DEFS.map(gd => ({
    ...gd,
    indices: features.filter(f => f.index >= gd.range[0] && f.index <= gd.range[1]).map(f => f.index),
  }));

  if (fetching) {
    return (
      <div style={{ padding: "60px 20px", textAlign: "center" }}>
        <div style={{ fontSize: 40, marginBottom: 16 }}>⏳</div>
        <div style={{ fontSize: 16, fontWeight: 600, color: "#475569" }}>Loading model & features from backend...</div>
        <div style={{ fontSize: 13, color: "#94a3b8", marginTop: 8 }}>Connecting to best_breast_cancer_model.pkl</div>
      </div>
    );
  }

  if (!features.length) {
    return (
      <div style={{ padding: "60px 20px", textAlign: "center" }}>
        <div style={{ fontSize: 40, marginBottom: 16 }}>❌</div>
        <div style={{ fontSize: 16, fontWeight: 600, color: "#dc2626" }}>Cannot connect to backend</div>
        <div style={{ fontSize: 13, color: "#64748b", marginTop: 8 }}>{errorMsg || "Make sure the Flask server is running on port 5000."}</div>
      </div>
    );
  }

  return (
    <div>
      {/* Model info banner */}
      {modelInfo && (
        <div style={{ background:"#f8fafc", border:"1px solid #e2e8f0", borderRadius:10, padding:"12px 18px", marginBottom:12, display:"flex", flexWrap:"wrap", gap:16, alignItems:"center", fontSize:12, color:"#475569" }}>
          <span>🤖 <strong style={{ color:"#0f172a" }}>{modelInfo.model_type}</strong> (best_breast_cancer_model.pkl)</span>
          <span>📊 {modelInfo.n_features} features</span>
          <span>🧬 {modelInfo.n_samples} samples ({modelInfo.n_malignant} mal · {modelInfo.n_benign} ben)</span>
          <span>🏫 {modelInfo.dataset}</span>
        </div>
      )}

      {/* Info banner */}
      <div style={{ background:"#f0f9ff", border:"1px solid #bae6fd", borderRadius:10, padding:"14px 18px", marginBottom:20, display:"flex", gap:12, alignItems:"flex-start" }}>
        <span style={{ fontSize:20, flexShrink:0 }}>🔬</span>
        <div style={{ fontSize:13, color:"#0c4a6e", lineHeight:1.7 }}>
          <strong>WDBC Feature Input:</strong> Enter the 30 FNA biopsy features below, grouped as <em>Mean</em>, <em>Standard Error</em>, and <em>Worst</em> for 10 cell nucleus properties.
          Use <strong style={{ color:"#16a34a" }}>Refill with Normal</strong> for benign averages or <strong style={{ color:"#dc2626" }}>Refill without Normal</strong> for malignant averages. Values are automatically scaled by StandardScaler before prediction.
        </div>
      </div>

      {/* Patient Assignment — doctors only */}
      {isDoctor && (
        <div style={{ background:"#fff", border:"1.5px solid #a78bfa", borderRadius:12, marginBottom:20, overflow:"hidden", boxShadow:"0 1px 5px rgba(0,0,0,0.05)" }}>
          <div style={{ background:"#7c3aed", padding:"13px 20px", display:"flex", alignItems:"center", gap:12 }}>
            <div style={{ width:34, height:34, borderRadius:8, flexShrink:0, background:"rgba(255,255,255,0.15)", display:"flex", alignItems:"center", justifyContent:"center", fontSize:18 }}>👤</div>
            <div>
              <div style={{ color:"#fff", fontWeight:700, fontSize:15 }}>Patient Assignment</div>
              <div style={{ color:"rgba(255,255,255,0.65)", fontSize:11, marginTop:2 }}>Select a registered patient or enter a name for this reading</div>
            </div>
          </div>
          <div style={{ padding:16, display:"grid", gridTemplateColumns:"1fr 1fr 1fr", gap:14 }}>
            <div>
              <label style={{ display:"block", fontSize:11, fontWeight:700, color:"#374151", marginBottom:5, textTransform:"uppercase", letterSpacing:0.5 }}>Select Patient</label>
              <select value={selectedPatientId} onChange={e => { setSelectedPatientId(e.target.value); if (e.target.value) setPatientName(""); }}
                style={{ width:"100%", padding:"9px 10px", fontSize:13, border:"1.5px solid #d1d5db", borderRadius:7, background:"#fff", color:"#111827", cursor:"pointer" }}>
                <option value="">— Unassigned —</option>
                {patients.map(p => <option key={p.id} value={p.id}>{p.full_name} (@{p.username})</option>)}
              </select>
            </div>
            <div>
              <label style={{ display:"block", fontSize:11, fontWeight:700, color:"#374151", marginBottom:5, textTransform:"uppercase", letterSpacing:0.5 }}>Or Patient Name</label>
              <input type="text" value={patientName} onChange={e => { setPatientName(e.target.value); if (e.target.value) setSelectedPatientId(""); }}
                placeholder="Name (if not registered)" style={{ width:"100%", padding:"8px 10px", fontSize:13, border:"1.5px solid #d1d5db", borderRadius:7, background:"#fff", color:"#111827", boxSizing:"border-box" }} />
            </div>
            <div>
              <label style={{ display:"block", fontSize:11, fontWeight:700, color:"#374151", marginBottom:5, textTransform:"uppercase", letterSpacing:0.5 }}>Clinical Notes</label>
              <input type="text" value={notes} onChange={e => setNotes(e.target.value)}
                placeholder="Optional notes..." style={{ width:"100%", padding:"8px 10px", fontSize:13, border:"1.5px solid #d1d5db", borderRadius:7, background:"#fff", color:"#111827", boxSizing:"border-box" }} />
            </div>
          </div>
        </div>
      )}

      {/* Refill controls */}
      <div style={{ background:"#fff", border:"1px solid #e2e8f0", borderRadius:12, padding:"16px 20px", marginBottom:20, boxShadow:"0 1px 4px rgba(0,0,0,0.05)" }}>
        <div style={{ fontSize:11, fontWeight:700, color:"#94a3b8", textTransform:"uppercase", letterSpacing:0.8, marginBottom:12 }}>Quick Refill — autofill {features.length} fields with WDBC class averages</div>
        <div style={{ display:"flex", flexWrap:"wrap", alignItems:"center", gap:10 }}>
          <Btn bg="#16a34a" onClick={() => refill("benign")}>↻ Refill with Normal (Benign)</Btn>
          <Btn bg="#dc2626" onClick={() => refill("malignant")}>↻ Refill without Normal (Malignant)</Btn>
          <button type="button" onClick={clearAll} style={{ display:"flex", alignItems:"center", gap:6, padding:"9px 16px", borderRadius:8, border:"1.5px solid #d1d5db", cursor:"pointer", background:"#f9fafb", color:"#6b7280", fontWeight:600, fontSize:13 }}>
            🗑 Clear All
          </button>
          <button type="button" onClick={loadHistory} style={{ display:"flex", alignItems:"center", gap:6, padding:"9px 16px", borderRadius:8, border:"1.5px solid #d1d5db", cursor:"pointer", background:"#f9fafb", color:"#6b7280", fontWeight:600, fontSize:13, marginLeft:"auto" }}>
            📋 My History
          </button>
          <div style={{ display:"flex", alignItems:"center", gap:10 }}>
            <div style={{ width:120, height:7, background:"#e5e7eb", borderRadius:99, overflow:"hidden" }}>
              <div style={{ height:"100%", borderRadius:99, background:filledCount===features.length?"#16a34a":"#2563eb", width:`${features.length ? (filledCount/features.length)*100 : 0}%`, transition:"width 0.3s" }}/>
            </div>
            <span style={{ fontSize:12, fontWeight:700, color:filledCount===features.length?"#16a34a":"#475569", minWidth:36 }}>{filledCount}/{features.length}</span>
          </div>
        </div>
      </div>

      {/* History panel */}
      {showHistory && (
        <div style={{ background:"#fff", border:"1px solid #e2e8f0", borderRadius:12, padding:"16px 20px", marginBottom:20, boxShadow:"0 1px 4px rgba(0,0,0,0.05)" }}>
          <div style={{ display:"flex", justifyContent:"space-between", alignItems:"center", marginBottom:12 }}>
            <span style={{ fontSize:14, fontWeight:700, color:"#0f172a" }}>{isDoctor ? "My Prediction History" : "My Readings"}</span>
            <button type="button" onClick={() => setShowHistory(false)} style={{ background:"none", border:"none", cursor:"pointer", fontSize:16, color:"#94a3b8" }}>✕</button>
          </div>
          {history.length === 0 ? (
            <p style={{ color:"#64748b", fontSize:13 }}>No predictions yet.</p>
          ) : (
            <div style={{ overflowX:"auto" }}>
              <table style={{ width:"100%", borderCollapse:"collapse", fontSize:12 }}>
                <thead>
                  <tr style={{ background:"#f8fafc" }}>
                    {["#","Prediction","Confidence","P(Mal)","P(Ben)", ...(isDoctor ? ["Patient","Notes"] : []),"Date"].map(h => (
                      <th key={h} style={{ padding:"8px 10px", textAlign:"left", fontWeight:700, color:"#475569", borderBottom:"1px solid #e2e8f0" }}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {history.map((h,i) => (
                    <tr key={h.id} style={{ background:i%2===0?"#fff":"#f8fafc", borderBottom:"1px solid #f1f5f9" }}>
                      <td style={{ padding:"7px 10px", color:"#94a3b8" }}>{i+1}</td>
                      <td style={{ padding:"7px 10px" }}>
                        <span style={{ padding:"2px 10px", borderRadius:99, fontSize:11, fontWeight:700, background:h.prediction==="Malignant"?"#fee2e2":"#dcfce7", color:h.prediction==="Malignant"?"#dc2626":"#16a34a" }}>{h.prediction}</span>
                      </td>
                      <td style={{ padding:"7px 10px", fontWeight:600 }}>{h.confidence.toFixed(1)}%</td>
                      <td style={{ padding:"7px 10px", color:"#dc2626" }}>{h.prob_malignant.toFixed(1)}%</td>
                      <td style={{ padding:"7px 10px", color:"#16a34a" }}>{h.prob_benign.toFixed(1)}%</td>
                      {isDoctor && <td style={{ padding:"7px 10px", color:"#374151" }}>{h.assigned_patient || h.patient_name || "Unassigned"}</td>}
                      {isDoctor && <td style={{ padding:"7px 10px", color:"#64748b", maxWidth:150, overflow:"hidden", textOverflow:"ellipsis", whiteSpace:"nowrap" }}>{h.notes || "—"}</td>}
                      <td style={{ padding:"7px 10px", color:"#64748b" }}>{new Date(h.created_at).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Feature groups */}
      <form onSubmit={handleSubmit}>
        {groups.map(group => (
          <div key={group.key} style={{ background:"#fff", border:`1.5px solid ${group.border}`, borderRadius:12, marginBottom:16, overflow:"hidden", boxShadow:"0 1px 5px rgba(0,0,0,0.05)" }}>
            <div style={{ background:group.headBg, padding:"13px 20px", display:"flex", alignItems:"center", gap:12 }}>
              <div style={{ width:34, height:34, borderRadius:8, flexShrink:0, background:"rgba(255,255,255,0.15)", display:"flex", alignItems:"center", justifyContent:"center", fontSize:16, fontWeight:900, color:"#fff", fontStyle:"italic" }}>{group.symbol}</div>
              <div style={{ flex:1 }}>
                <div style={{ color:"#fff", fontWeight:700, fontSize:15 }}>{group.label}</div>
                <div style={{ color:"rgba(255,255,255,0.6)", fontSize:11, marginTop:2 }}>{group.subtitle}</div>
              </div>
              {group.indices.length > 0 && (
                <div style={{ background:"rgba(255,255,255,0.12)", borderRadius:6, padding:"4px 12px", color:"rgba(255,255,255,0.85)", fontSize:11, fontWeight:600 }}>
                  Features {group.indices[0]+1}–{group.indices[group.indices.length-1]+1}
                </div>
              )}
            </div>
            <div style={{ display:"grid", gridTemplateColumns:"repeat(auto-fill, minmax(175px, 1fr))", gap:12, padding:16, background:group.light }}>
              {group.indices.map(idx => {
                const f = features.find(ft => ft.index === idx); if (!f) return null;
                const v = vals[f.name] ?? ""; const filled = v.trim() !== "";
                return (
                  <div key={f.name}>
                    <label style={{ display:"block", fontSize:11, fontWeight:700, color:"#374151", marginBottom:4, textTransform:"uppercase", letterSpacing:0.5 }}>{fmtName(f.name)}</label>
                    <input type="number" step="any" value={v} onChange={e => setVals(p => ({...p, [f.name]: e.target.value}))} placeholder={f.benign_avg.toFixed(4)}
                      style={{ width:"100%", padding:"8px 10px", fontSize:13, border:`1.5px solid ${filled?group.accent:"#d1d5db"}`, borderRadius:7, outline:"none", background:filled?"#fff":"#fafafa", boxSizing:"border-box", color:"#111827" }} />
                    <div style={{ display:"flex", justifyContent:"space-between", fontSize:10, marginTop:3 }}>
                      <span style={{ color:"#16a34a", fontWeight:600 }}>B: {f.benign_avg.toFixed(3)}</span>
                      <span style={{ color:"#dc2626", fontWeight:600 }}>M: {f.malignant_avg.toFixed(3)}</span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ))}

        {errorMsg && (
          <div style={{ background:"#fef2f2", border:"1px solid #fca5a5", borderRadius:10, padding:"12px 16px", marginBottom:16, display:"flex", gap:10, color:"#dc2626", fontSize:13 }}>
            <span style={{ fontSize:18, flexShrink:0 }}>⚠️</span><span>{errorMsg}</span>
          </div>
        )}

        <button type="submit" disabled={loading} style={{
          width:"100%", padding:"16px", background:loading?"#9ca3af":"linear-gradient(135deg, #1d4ed8, #2563eb)",
          color:"#fff", fontWeight:700, fontSize:16, border:"none", borderRadius:12,
          cursor:loading?"not-allowed":"pointer", display:"flex", alignItems:"center", justifyContent:"center", gap:10,
          boxShadow:loading?"none":"0 4px 16px rgba(37,99,235,0.4)",
        }}>
          {loading ? "⏳ Analysing FNA Measurements..." : `✓ Run Prediction with ${modelInfo?.model_type || "Model"}`}
        </button>
      </form>

      {result && <ResultPanel result={result} />}

      <style>{`
        @keyframes spin { to { transform: rotate(360deg); } }
        input[type=number]::-webkit-inner-spin-button, input[type=number]::-webkit-outer-spin-button { -webkit-appearance: none; margin: 0; }
        input[type=number] { -moz-appearance: textfield; }
        input:focus { outline: none !important; box-shadow: 0 0 0 3px rgba(37,99,235,0.18) !important; border-color: #2563eb !important; }
      `}</style>
    </div>
  );
};

// ── Button helper ─────────────────────────────────────────────────────────────
const Btn: React.FC<{ bg: string; onClick: () => void; children: React.ReactNode }> = ({ bg, onClick, children }) => (
  <button type="button" onClick={onClick} style={{ display:"flex", alignItems:"center", gap:7, padding:"9px 18px", borderRadius:8, border:"none", cursor:"pointer", background:bg, color:"#fff", fontWeight:600, fontSize:13, boxShadow:`0 2px 8px ${bg}44` }}>
    {children}
  </button>
);

// ── Result Panel ──────────────────────────────────────────────────────────────
const ResultPanel: React.FC<{ result: PredictionResult }> = ({ result }) => {
  const [showAll, setShowAll] = useState(false);
  const mal = result.prediction === "Malignant";
  const ac = mal ? "#dc2626" : "#16a34a";
  const bg = mal ? "#fef2f2" : "#f0fdf4";
  const bc = mal ? "#fca5a5" : "#bbf7d0";
  const sorted = [...result.feature_analysis].sort((a,b) => Math.abs(b.z_score) - Math.abs(a.z_score));
  const displayed = showAll ? sorted : sorted.slice(0, 10);

  return (
    <div id="result-section" style={{ marginTop:28 }}>
      <div style={{ background:bg, border:`2px solid ${bc}`, borderRadius:16, overflow:"hidden", boxShadow:`0 6px 24px ${ac}22` }}>
        <div style={{ background:ac, padding:"22px 28px", display:"flex", alignItems:"center", gap:18 }}>
          <div style={{ width:56, height:56, borderRadius:14, background:"rgba(255,255,255,0.2)", display:"flex", alignItems:"center", justifyContent:"center", fontSize:30, flexShrink:0 }}>
            {mal ? "⚠️" : "✅"}
          </div>
          <div style={{ flex:1 }}>
            <div style={{ color:"#fff", fontSize:30, fontWeight:900, lineHeight:1 }}>{result.prediction.toUpperCase()}</div>
            <div style={{ color:"rgba(255,255,255,0.75)", fontSize:14, marginTop:5 }}>Model confidence: <strong style={{ color:"#fff" }}>{result.confidence.toFixed(1)}%</strong> · {result.model_name || "best_breast_cancer_model.pkl"}</div>
          </div>
        </div>
        <div style={{ padding:"22px 26px" }}>
          <div style={{ marginBottom:24 }}>
            <div style={{ fontSize:11, fontWeight:700, color:"#374151", textTransform:"uppercase", letterSpacing:0.8, marginBottom:12 }}>Class Probabilities</div>
            <ProbBar label="Benign" pct={result.probability_benign} color="#16a34a" />
            <ProbBar label="Malignant" pct={result.probability_malignant} color="#dc2626" />
          </div>
          <div style={{ marginBottom:20 }}>
            <div style={{ fontSize:11, fontWeight:700, color:"#374151", textTransform:"uppercase", letterSpacing:0.8, marginBottom:8 }}>Feature Analysis — Ranked by Z-score</div>
            <div style={{ overflowX:"auto", border:"1px solid #e2e8f0", borderRadius:10 }}>
              <table style={{ width:"100%", borderCollapse:"collapse", fontSize:13 }}>
                <thead>
                  <tr style={{ background:"#f8fafc" }}>
                    {["#","Feature","Value","Z-score","Status"].map(h => (
                      <th key={h} style={{ padding:"10px 14px", textAlign:h==="Value"||h==="Z-score"?"right":"left", fontWeight:700, color:"#475569", fontSize:11, borderBottom:"1px solid #e2e8f0" }}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {displayed.map((fa,i) => {
                    const hi = fa.z_score > 1; const lo = fa.z_score < -1;
                    return (
                      <tr key={fa.name} style={{ background:i%2===0?"#fff":"#f8fafc", borderBottom:"1px solid #f1f5f9" }}>
                        <td style={{ padding:"9px 14px", color:"#94a3b8", fontSize:11 }}>{i+1}</td>
                        <td style={{ padding:"9px 14px", color:"#111", fontWeight:500 }}>{fa.name}</td>
                        <td style={{ padding:"9px 14px", textAlign:"right", fontFamily:"monospace", fontSize:12 }}>{fa.value.toFixed(4)}</td>
                        <td style={{ padding:"9px 14px", textAlign:"right", fontFamily:"monospace", fontSize:12, fontWeight:700, color:hi?"#dc2626":lo?"#16a34a":"#64748b" }}>{fa.z_score > 0 ? "+" : ""}{fa.z_score.toFixed(3)}</td>
                        <td style={{ padding:"9px 14px" }}>
                          <span style={{ padding:"3px 10px", borderRadius:99, fontSize:11, fontWeight:700, background:hi?"#fee2e2":lo?"#dcfce7":"#f1f5f9", color:hi?"#dc2626":lo?"#16a34a":"#64748b" }}>
                            {hi?"↑ High":lo?"↓ Low":"● Normal"}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            {result.feature_analysis.length > 10 && (
              <button type="button" onClick={() => setShowAll(!showAll)} style={{ marginTop:10, width:"100%", padding:"9px", border:"1px solid #e2e8f0", borderRadius:8, background:"#f8fafc", cursor:"pointer", fontSize:13, color:"#475569", fontWeight:600 }}>
                {showAll ? "▲ Show Top 10" : "▼ Show All 30 Features"}
              </button>
            )}
          </div>
          <div style={{ background:"#fffbeb", border:"1px solid #fde68a", borderRadius:10, padding:"12px 16px", fontSize:12, color:"#92400e", lineHeight:1.6 }}>
            <strong>⚕ Clinical Disclaimer:</strong> This result is from a ML model trained on the WDBC dataset for academic purposes. It is not medical advice. Consult a qualified healthcare professional.
          </div>
        </div>
      </div>
    </div>
  );
};

const ProbBar: React.FC<{ label: string; pct: number; color: string }> = ({ label, pct, color }) => (
  <div style={{ marginBottom:12 }}>
    <div style={{ display:"flex", justifyContent:"space-between", marginBottom:5 }}>
      <span style={{ fontSize:13, fontWeight:600, color, display:"flex", alignItems:"center", gap:7 }}>
        <span style={{ width:10, height:10, borderRadius:"50%", background:color, display:"inline-block" }}/>{label}
      </span>
      <span style={{ fontSize:14, fontWeight:800, color }}>{pct.toFixed(1)}%</span>
    </div>
    <div style={{ height:12, background:"#e5e7eb", borderRadius:99, overflow:"hidden" }}>
      <div style={{ height:"100%", background:color, borderRadius:99, width:`${pct}%`, transition:"width 1.2s ease" }}/>
    </div>
  </div>
);

export default PredictionForm;
