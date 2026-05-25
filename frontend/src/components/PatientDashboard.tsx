import React, { useState, useEffect } from "react";

interface FeatureAnalysis {
  name: string; value: number; z_score: number; status: "high" | "low" | "normal";
}
interface Reading {
  id: number; prediction: string; confidence: number; prob_malignant: number;
  prob_benign: number; notes: string; created_at: string; doctor_name: string;
  feature_analysis: FeatureAnalysis[];
}

const API = "http://localhost:5000/api";

interface Props { token: string; userName?: string; }

const PatientDashboard: React.FC<Props> = ({ token, userName }) => {
  const [readings, setReadings] = useState<Reading[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<number | null>(null);

  useEffect(() => {
    let cancelled = false;
    const load = async () => {
      try {
        const res = await fetch(`${API}/my-readings`, { headers: { Authorization: `Bearer ${token}` } });
        if (!res.ok) throw new Error("Failed to load readings.");
        const data = await res.json();
        if (!cancelled) { setReadings(data.readings || []); setLoading(false); }
      } catch (err) {
        if (!cancelled) { setError(err instanceof Error ? err.message : "Error loading readings."); setLoading(false); }
      }
    };
    load();
    return () => { cancelled = true; };
  }, [token]);

  if (loading) {
    return (
      <div style={{ padding: "60px 20px", textAlign: "center" }}>
        <div style={{ fontSize: 40, marginBottom: 16 }}>⏳</div>
        <div style={{ fontSize: 16, fontWeight: 600, color: "#475569" }}>Loading your readings...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ padding: "60px 20px", textAlign: "center" }}>
        <div style={{ fontSize: 40, marginBottom: 16 }}>❌</div>
        <div style={{ fontSize: 16, fontWeight: 600, color: "#dc2626" }}>{error}</div>
      </div>
    );
  }

  const malCount = readings.filter(r => r.prediction === "Malignant").length;
  const benCount = readings.filter(r => r.prediction === "Benign").length;

  return (
    <div>
      {/* Welcome banner */}
      <div style={{ background: "linear-gradient(135deg, #1e40af, #3b82f6)", borderRadius: 16, padding: "28px 32px", marginBottom: 24, color: "#fff", boxShadow: "0 4px 20px rgba(30,64,175,0.25)" }}>
        <div style={{ fontSize: 26, fontWeight: 800 }}>Welcome{userName ? `, ${userName}` : ""}</div>
        <div style={{ fontSize: 14, marginTop: 6, opacity: 0.8 }}>Your medical readings assigned by your doctor are listed below.</div>
        <div style={{ display: "flex", gap: 20, marginTop: 18 }}>
          <StatCard label="Total Readings" value={readings.length} icon="📋" />
          <StatCard label="Benign" value={benCount} icon="✅" color="#16a34a" />
          <StatCard label="Malignant" value={malCount} icon="⚠️" color="#dc2626" />
        </div>
      </div>

      {readings.length === 0 ? (
        <div style={{ background: "#fff", border: "1px solid #e2e8f0", borderRadius: 12, padding: "48px 20px", textAlign: "center" }}>
          <div style={{ fontSize: 48, marginBottom: 12 }}>📭</div>
          <div style={{ fontSize: 18, fontWeight: 700, color: "#334155" }}>No Readings Yet</div>
          <div style={{ fontSize: 14, color: "#64748b", marginTop: 8 }}>Your doctor hasn't assigned any readings to your account yet.</div>
        </div>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {readings.map((r, idx) => {
            const mal = r.prediction === "Malignant";
            const ac = mal ? "#dc2626" : "#16a34a";
            const bg = mal ? "#fef2f2" : "#f0fdf4";
            const bc = mal ? "#fecdd3" : "#bbf7d0";
            const isExpanded = expanded === r.id;
            const topFeatures = r.feature_analysis
              ? [...r.feature_analysis].sort((a, b) => Math.abs(b.z_score) - Math.abs(a.z_score)).slice(0, 10)
              : [];

            return (
              <div key={r.id} style={{ background: "#fff", border: `1.5px solid ${bc}`, borderRadius: 14, overflow: "hidden", boxShadow: `0 2px 10px ${ac}11` }}>
                {/* Header */}
                <div
                  onClick={() => setExpanded(isExpanded ? null : r.id)}
                  style={{ background: bg, padding: "16px 22px", display: "flex", alignItems: "center", gap: 16, cursor: "pointer", userSelect: "none" }}
                >
                  <div style={{ width: 46, height: 46, borderRadius: 12, background: ac, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 22, flexShrink: 0, color: "#fff", fontWeight: 900 }}>
                    {mal ? "⚠️" : "✅"}
                  </div>
                  <div style={{ flex: 1 }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                      <span style={{ fontSize: 20, fontWeight: 800, color: ac }}>{r.prediction.toUpperCase()}</span>
                      <span style={{ padding: "2px 12px", borderRadius: 99, fontSize: 12, fontWeight: 700, background: `${ac}18`, color: ac }}>
                        {r.confidence.toFixed(1)}% confidence
                      </span>
                    </div>
                    <div style={{ fontSize: 12, color: "#64748b", marginTop: 4 }}>
                      Reading #{idx + 1} · Dr. {r.doctor_name} · {new Date(r.created_at).toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" })}
                    </div>
                  </div>
                  <span style={{ fontSize: 18, color: "#94a3b8", transition: "transform 0.2s", transform: isExpanded ? "rotate(180deg)" : "none" }}>▼</span>
                </div>

                {/* Expanded details */}
                {isExpanded && (
                  <div style={{ padding: "18px 22px", borderTop: `1px solid ${bc}` }}>
                    {/* Probability bars */}
                    <div style={{ marginBottom: 20 }}>
                      <div style={{ fontSize: 11, fontWeight: 700, color: "#374151", textTransform: "uppercase", letterSpacing: 0.8, marginBottom: 10 }}>Class Probabilities</div>
                      <ProbBar label="Benign" pct={r.prob_benign} color="#16a34a" />
                      <ProbBar label="Malignant" pct={r.prob_malignant} color="#dc2626" />
                    </div>

                    {/* Doctor Notes */}
                    {r.notes && (
                      <div style={{ background: "#f8fafc", border: "1px solid #e2e8f0", borderRadius: 8, padding: "10px 14px", marginBottom: 16, fontSize: 13, color: "#334155" }}>
                        <strong>Doctor's Notes:</strong> {r.notes}
                      </div>
                    )}

                    {/* Top features */}
                    {topFeatures.length > 0 && (
                      <div>
                        <div style={{ fontSize: 11, fontWeight: 700, color: "#374151", textTransform: "uppercase", letterSpacing: 0.8, marginBottom: 8 }}>Top 10 Features by Z-score</div>
                        <div style={{ overflowX: "auto", border: "1px solid #e2e8f0", borderRadius: 8 }}>
                          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
                            <thead>
                              <tr style={{ background: "#f8fafc" }}>
                                {["#", "Feature", "Value", "Z-score", "Status"].map(h => (
                                  <th key={h} style={{ padding: "8px 12px", textAlign: h === "Value" || h === "Z-score" ? "right" : "left", fontWeight: 700, color: "#475569", fontSize: 11, borderBottom: "1px solid #e2e8f0" }}>{h}</th>
                                ))}
                              </tr>
                            </thead>
                            <tbody>
                              {topFeatures.map((fa, i) => {
                                const hi = fa.z_score > 1; const lo = fa.z_score < -1;
                                return (
                                  <tr key={fa.name} style={{ background: i % 2 === 0 ? "#fff" : "#f8fafc" }}>
                                    <td style={{ padding: "7px 12px", color: "#94a3b8", fontSize: 11 }}>{i + 1}</td>
                                    <td style={{ padding: "7px 12px", color: "#111", fontWeight: 500 }}>{fa.name}</td>
                                    <td style={{ padding: "7px 12px", textAlign: "right", fontFamily: "monospace", fontSize: 11 }}>{fa.value.toFixed(4)}</td>
                                    <td style={{ padding: "7px 12px", textAlign: "right", fontFamily: "monospace", fontWeight: 700, color: hi ? "#dc2626" : lo ? "#16a34a" : "#64748b" }}>
                                      {fa.z_score > 0 ? "+" : ""}{fa.z_score.toFixed(3)}
                                    </td>
                                    <td style={{ padding: "7px 12px" }}>
                                      <span style={{ padding: "2px 8px", borderRadius: 99, fontSize: 10, fontWeight: 700, background: hi ? "#fee2e2" : lo ? "#dcfce7" : "#f1f5f9", color: hi ? "#dc2626" : lo ? "#16a34a" : "#64748b" }}>
                                        {hi ? "↑ High" : lo ? "↓ Low" : "● Normal"}
                                      </span>
                                    </td>
                                  </tr>
                                );
                              })}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    )}

                    {/* Disclaimer */}
                    <div style={{ background: "#fffbeb", border: "1px solid #fde68a", borderRadius: 8, padding: "10px 14px", fontSize: 11, color: "#92400e", marginTop: 16, lineHeight: 1.6 }}>
                      <strong>⚕ Clinical Disclaimer:</strong> This result is from a ML model trained on the WDBC dataset for academic purposes. It is not medical advice. Always follow your doctor's guidance.
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

const StatCard: React.FC<{ label: string; value: number; icon: string; color?: string }> = ({ label, value, icon, color }) => (
  <div style={{ background: "rgba(255,255,255,0.12)", borderRadius: 10, padding: "12px 18px", display: "flex", alignItems: "center", gap: 10, minWidth: 130 }}>
    <span style={{ fontSize: 22 }}>{icon}</span>
    <div>
      <div style={{ fontSize: 22, fontWeight: 800, color: color || "#fff" }}>{value}</div>
      <div style={{ fontSize: 11, opacity: 0.7, color: "#fff" }}>{label}</div>
    </div>
  </div>
);

const ProbBar: React.FC<{ label: string; pct: number; color: string }> = ({ label, pct, color }) => (
  <div style={{ marginBottom: 10 }}>
    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
      <span style={{ fontSize: 12, fontWeight: 600, color, display: "flex", alignItems: "center", gap: 6 }}>
        <span style={{ width: 9, height: 9, borderRadius: "50%", background: color, display: "inline-block" }} />{label}
      </span>
      <span style={{ fontSize: 13, fontWeight: 800, color }}>{pct.toFixed(1)}%</span>
    </div>
    <div style={{ height: 10, background: "#e5e7eb", borderRadius: 99, overflow: "hidden" }}>
      <div style={{ height: "100%", background: color, borderRadius: 99, width: `${pct}%`, transition: "width 1s ease" }} />
    </div>
  </div>
);

export default PatientDashboard;
