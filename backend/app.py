"""
Breast Cancer Detection — Flask REST API with Role-Based Auth
Wenzhou University | Student: Enes Dagtasoglu (22511160023) | Advisor: Yi Chen
=========================================================================
Roles:
  admin   → Full dashboard, manage users/doctors, view all predictions
  doctor  → Enter FNA readings, assign predictions to patients
  patient → Login and view only readings assigned to them
=========================================================================
Uses best_breast_cancer_model.pkl (LogisticRegression) + feature_scaler.pkl
SQLite database · No environment variables — paths relative to this file.
"""

import os
import sqlite3
import secrets
import hashlib
import json
import numpy as np
import joblib
from functools import wraps
from flask import Flask, request, jsonify, g
from flask_cors import CORS
from sklearn.datasets import load_breast_cancer

# ── Paths ────────────────────────────────────────────────────────────────────
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DB_PATH = os.path.join(HERE, "breast_cancer.db")

model = joblib.load(os.path.join(ROOT, "best_breast_cancer_model.pkl"))
scaler = joblib.load(os.path.join(ROOT, "feature_scaler.pkl"))

# ── Dataset constants ────────────────────────────────────────────────────────
_data = load_breast_cancer()
FEATURE_NAMES = [str(f) for f in _data.feature_names]

_mal = _data.data[_data.target == 0]
_ben = _data.data[_data.target == 1]

BENIGN_AVG = _ben.mean(axis=0)
MALIGNANT_AVG = _mal.mean(axis=0)
POP_MEAN = _data.data.mean(axis=0)
POP_STD = _data.data.std(axis=0)
FEAT_MIN = _data.data.min(axis=0)
FEAT_MAX = _data.data.max(axis=0)

# ── Notebook model comparison data ───────────────────────────────────────────
NOTEBOOK_MODELS = [
    {"name":"Logistic Regression","type":"Linear","params":"C=1.0, max_iter=1000, penalty=l2","accuracy":0.9765,"precision":0.9818,"recall":0.9818,"f1_score":0.9818,"roc_auc":0.9969,"cv_accuracy_mean":0.9724,"cv_accuracy_std":0.0218,"description":"Linear model estimating class probabilities. Best overall — saved as best_breast_cancer_model.pkl.","is_best":True},
    {"name":"SVM (RBF Kernel)","type":"Kernel","params":"C=1.0, gamma=scale, kernel=rbf","accuracy":0.9647,"precision":0.9636,"recall":0.9818,"f1_score":0.9726,"roc_auc":0.9948,"cv_accuracy_mean":0.9699,"cv_accuracy_std":0.0234,"description":"Finds optimal hyperplane with RBF kernel for non-linear boundaries.","is_best":False},
    {"name":"Decision Tree","type":"Tree","params":"max_depth=5","accuracy":0.9412,"precision":0.9464,"recall":0.9636,"f1_score":0.9549,"roc_auc":0.9497,"cv_accuracy_mean":0.9372,"cv_accuracy_std":0.0359,"description":"Tree-based model with feature threshold splits. Pruned with max_depth=5.","is_best":False},
    {"name":"Random Forest","type":"Ensemble","params":"n_estimators=100","accuracy":0.9647,"precision":0.9818,"recall":0.9636,"f1_score":0.9726,"roc_auc":0.9972,"cv_accuracy_mean":0.9649,"cv_accuracy_std":0.0230,"description":"Ensemble of 100 decision trees. Provides feature importance.","is_best":False},
    {"name":"K-Nearest Neighbors","type":"Instance-based","params":"n_neighbors=5, metric=minkowski","accuracy":0.9529,"precision":0.9643,"recall":0.9636,"f1_score":0.9640,"roc_auc":0.9855,"cv_accuracy_mean":0.9548,"cv_accuracy_std":0.0274,"description":"Classifies by majority vote among K nearest neighbours.","is_best":False},
]

FEATURE_IMPORTANCE = [
    ("worst concave points",0.1521),("worst perimeter",0.1344),("worst radius",0.1103),
    ("mean concave points",0.1082),("worst area",0.0924),("mean concavity",0.0613),
    ("worst concavity",0.0544),("mean radius",0.0467),("mean perimeter",0.0459),
    ("worst texture",0.0213),("mean area",0.0199),("area error",0.0189),
    ("worst smoothness",0.0163),("mean texture",0.0131),("worst symmetry",0.0117),
]

DATASET_INFO = {
    "name":"Wisconsin Diagnostic Breast Cancer (WDBC)","source":"sklearn.datasets.load_breast_cancer()",
    "total_samples":569,"n_features":30,"n_malignant":212,"n_benign":357,
    "split":{"train":398,"validation":85,"test":86,"ratio":"70% / 15% / 15%","strategy":"Stratified","random_state":42},
    "preprocessing":"StandardScaler (fit on train only)",
    "feature_groups":[{"name":"Mean Features","indices":"0-9","count":10},{"name":"Standard Error Features","indices":"10-19","count":10},{"name":"Worst Features","indices":"20-29","count":10}],
    "evaluation_metrics":["Accuracy","Precision","Recall","F1-Score","ROC-AUC"],
    "cross_validation":"10-Fold Stratified CV","hyperparameter_tuning":"GridSearchCV (RF + SVM)","explainability":"SHAP values (TreeExplainer)",
}


# ── Database ─────────────────────────────────────────────────────────────────
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'patient',
        full_name TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )""")

    # predictions: doctor enters readings, optionally assigns to a patient
    conn.execute("""CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_id INTEGER NOT NULL,
        patient_id INTEGER,
        patient_name TEXT,
        features TEXT NOT NULL,
        prediction TEXT NOT NULL,
        confidence REAL NOT NULL,
        prob_malignant REAL NOT NULL,
        prob_benign REAL NOT NULL,
        notes TEXT DEFAULT '',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (doctor_id) REFERENCES users(id),
        FOREIGN KEY (patient_id) REFERENCES users(id)
    )""")

    conn.execute("""CREATE TABLE IF NOT EXISTS tokens (
        token TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )""")

    def add_user(username, password, role, full_name):
        h = hashlib.sha256(password.encode()).hexdigest()
        try:
            conn.execute("INSERT INTO users (username,password_hash,role,full_name) VALUES (?,?,?,?)",
                         (username, h, role, full_name))
        except sqlite3.IntegrityError:
            pass

    add_user("admin",   "admin123",   "admin",   "System Administrator")
    add_user("doctor",  "doctor123",  "doctor",  "Dr. Demo Physician")
    add_user("doctor2", "doctor123",  "doctor",  "Dr. Sarah Wilson")
    add_user("enes",    "enes123",    "admin",   "Enes Dagtasoglu")
    add_user("patient1","patient123", "patient", "Alice Johnson")
    add_user("patient2","patient123", "patient", "Bob Smith")
    conn.commit()
    conn.close()


def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()


# ── Auth helpers ─────────────────────────────────────────────────────────────
def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not token:
            return jsonify({"error": "Authentication required."}), 401
        db = get_db()
        row = db.execute(
            "SELECT u.id, u.username, u.role, u.full_name FROM tokens t "
            "JOIN users u ON t.user_id = u.id WHERE t.token = ?", (token,)
        ).fetchone()
        if not row:
            return jsonify({"error": "Invalid or expired token."}), 401
        g.user = dict(row)
        return f(*args, **kwargs)
    return decorated


def require_role(*roles):
    """Decorator factory: require_role('admin','doctor')"""
    def decorator(f):
        @wraps(f)
        @require_auth
        def decorated(*args, **kwargs):
            if g.user["role"] not in roles:
                return jsonify({"error": f"Access denied. Required role: {' or '.join(roles)}."}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


# ── Flask app ────────────────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app)
init_db()


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ═════════════════════════════════════════════════════════════════════════════
#  AUTH ENDPOINTS
# ═════════════════════════════════════════════════════════════════════════════

@app.route("/api/auth/login", methods=["POST"])
def login():
    body = request.get_json(silent=True)
    if not body or "username" not in body or "password" not in body:
        return jsonify({"error": "Username and password required."}), 400
    username = body["username"].strip()
    password = body["password"]
    db = get_db()
    user = db.execute(
        "SELECT id, username, role, full_name, password_hash FROM users WHERE username = ?",
        (username,)).fetchone()
    if not user or user["password_hash"] != hash_pw(password):
        return jsonify({"error": "Invalid username or password."}), 401
    token = secrets.token_hex(32)
    db.execute("INSERT INTO tokens (token, user_id) VALUES (?, ?)", (token, user["id"]))
    db.commit()
    return jsonify({
        "token": token,
        "user": {"id": user["id"], "username": user["username"],
                 "role": user["role"], "full_name": user["full_name"]},
    })


@app.route("/api/auth/signup", methods=["POST"])
def signup():
    """Public signup — creates a 'patient' account."""
    body = request.get_json(silent=True)
    if not body:
        return jsonify({"error": "Request body required."}), 400
    username = body.get("username", "").strip()
    password = body.get("password", "")
    full_name = body.get("full_name", "").strip()
    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400
    if len(username) < 3:
        return jsonify({"error": "Username must be at least 3 characters."}), 400
    if len(password) < 4:
        return jsonify({"error": "Password must be at least 4 characters."}), 400
    db = get_db()
    try:
        db.execute("INSERT INTO users (username,password_hash,role,full_name) VALUES (?,?,?,?)",
                   (username, hash_pw(password), "patient", full_name or username))
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": f"Username '{username}' is already taken."}), 409
    user = db.execute("SELECT id,username,role,full_name FROM users WHERE username=?", (username,)).fetchone()
    token = secrets.token_hex(32)
    db.execute("INSERT INTO tokens (token, user_id) VALUES (?, ?)", (token, user["id"]))
    db.commit()
    return jsonify({"message": f"Account created.", "token": token, "user": dict(user)}), 201


@app.route("/api/auth/logout", methods=["POST"])
@require_auth
def logout():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    db = get_db()
    db.execute("DELETE FROM tokens WHERE token = ?", (token,))
    db.commit()
    return jsonify({"message": "Logged out."})


@app.route("/api/auth/me", methods=["GET"])
@require_auth
def me():
    return jsonify({"user": g.user})


@app.route("/api/auth/register", methods=["POST"])
@require_role("admin")
def register():
    """Admin creates any user (admin/doctor/patient)."""
    body = request.get_json(silent=True)
    if not body:
        return jsonify({"error": "Request body required."}), 400
    username = body.get("username", "").strip()
    password = body.get("password", "")
    role = body.get("role", "patient")
    full_name = body.get("full_name", "")
    if not username or not password:
        return jsonify({"error": "Username and password required."}), 400
    if len(password) < 4:
        return jsonify({"error": "Password must be at least 4 characters."}), 400
    if role not in ("patient", "doctor", "admin"):
        return jsonify({"error": "Role must be 'patient', 'doctor', or 'admin'."}), 400
    db = get_db()
    try:
        db.execute("INSERT INTO users (username,password_hash,role,full_name) VALUES (?,?,?,?)",
                   (username, hash_pw(password), role, full_name))
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": f"Username '{username}' already exists."}), 409
    return jsonify({"message": f"User '{username}' created.", "role": role}), 201


# ═════════════════════════════════════════════════════════════════════════════
#  SHARED DATA ENDPOINTS
# ═════════════════════════════════════════════════════════════════════════════

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model": type(model).__name__})


@app.route("/api/features", methods=["GET"])
@require_auth
def get_features():
    features = []
    for i, name in enumerate(FEATURE_NAMES):
        features.append({
            "index": i, "name": name,
            "min": round(float(FEAT_MIN[i]), 6), "max": round(float(FEAT_MAX[i]), 6),
            "benign_avg": round(float(BENIGN_AVG[i]), 6),
            "malignant_avg": round(float(MALIGNANT_AVG[i]), 6),
            "pop_mean": round(float(POP_MEAN[i]), 6),
        })
    return jsonify({"features": features, "count": len(features)})


@app.route("/api/model-info", methods=["GET"])
@require_auth
def model_info():
    return jsonify({
        "model_type": type(model).__name__,
        "model_file": "best_breast_cancer_model.pkl",
        "n_features": int(model.n_features_in_),
        "classes": [int(c) for c in model.classes_],
        "class_labels": {"0": "Malignant", "1": "Benign"},
        "dataset": "Wisconsin Diagnostic Breast Cancer (WDBC)",
        "n_samples": int(_data.data.shape[0]),
        "n_malignant": int((_data.target == 0).sum()),
        "n_benign": int((_data.target == 1).sum()),
        "university": "Wenzhou University",
        "student": "Enes Dagtasoglu (22511160023)",
        "advisor": "Yi Chen",
    })


# ═════════════════════════════════════════════════════════════════════════════
#  DOCTOR ENDPOINTS — enter readings & assign to patients
# ═════════════════════════════════════════════════════════════════════════════

@app.route("/api/patients", methods=["GET"])
@require_role("doctor", "admin")
def list_patients():
    """List all patient accounts (for doctor's patient selector)."""
    db = get_db()
    rows = db.execute(
        "SELECT id, username, full_name, created_at FROM users WHERE role='patient' ORDER BY full_name"
    ).fetchall()
    return jsonify({"patients": [dict(r) for r in rows]})


@app.route("/api/predict", methods=["POST"])
@require_role("doctor", "admin")
def predict():
    """Doctor enters FNA readings, optionally assigns to a patient."""
    body = request.get_json(silent=True)
    if not body or "features" not in body:
        return jsonify({"error": "Missing 'features' key."}), 400
    raw = body["features"]
    if not isinstance(raw, list) or len(raw) != 30:
        return jsonify({"error": "Expected exactly 30 numeric values."}), 400
    try:
        vals = [float(v) for v in raw]
    except (ValueError, TypeError):
        return jsonify({"error": "All values must be numeric."}), 400

    patient_id = body.get("patient_id")  # optional
    patient_name = body.get("patient_name", "")  # fallback name if no account
    notes = body.get("notes", "")

    # Validate patient_id exists and is a patient
    if patient_id:
        db = get_db()
        pat = db.execute("SELECT id, full_name FROM users WHERE id=? AND role='patient'",
                         (patient_id,)).fetchone()
        if not pat:
            return jsonify({"error": "Patient not found."}), 404
        patient_name = pat["full_name"] or patient_name

    x = np.array(vals).reshape(1, -1)
    x_scaled = scaler.transform(x)
    pred = int(model.predict(x_scaled)[0])
    proba = model.predict_proba(x_scaled)[0]
    label = "Benign" if pred == 1 else "Malignant"
    confidence = float(proba[pred]) * 100
    z_scores = (np.array(vals) - POP_MEAN) / (POP_STD + 1e-9)

    feature_analysis = []
    for i, name in enumerate(FEATURE_NAMES):
        z = float(z_scores[i])
        feature_analysis.append({
            "name": name, "value": round(vals[i], 6),
            "z_score": round(z, 3),
            "status": "high" if z > 1.0 else ("low" if z < -1.0 else "normal"),
        })

    db = get_db()
    cur = db.execute(
        "INSERT INTO predictions (doctor_id, patient_id, patient_name, features, "
        "prediction, confidence, prob_malignant, prob_benign, notes) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        (g.user["id"], patient_id, patient_name, json.dumps(vals), label,
         round(confidence, 2), round(float(proba[0]) * 100, 2),
         round(float(proba[1]) * 100, 2), notes))
    db.commit()

    return jsonify({
        "prediction": label, "prediction_code": pred,
        "confidence": round(confidence, 2),
        "probability_malignant": round(float(proba[0]) * 100, 2),
        "probability_benign": round(float(proba[1]) * 100, 2),
        "feature_analysis": feature_analysis,
        "model_name": type(model).__name__,
        "model_file": "best_breast_cancer_model.pkl",
        "prediction_id": cur.lastrowid,
        "assigned_to": patient_name or "Unassigned",
    })


@app.route("/api/doctor/predictions", methods=["GET"])
@require_role("doctor")
def doctor_predictions():
    """Doctor's own prediction history."""
    db = get_db()
    rows = db.execute(
        "SELECT p.id, p.prediction, p.confidence, p.prob_malignant, p.prob_benign, "
        "p.patient_name, p.notes, p.created_at, "
        "COALESCE(u.full_name, p.patient_name, 'Unassigned') as assigned_patient "
        "FROM predictions p LEFT JOIN users u ON p.patient_id = u.id "
        "WHERE p.doctor_id = ? ORDER BY p.created_at DESC LIMIT 100",
        (g.user["id"],)).fetchall()
    return jsonify({"predictions": [dict(r) for r in rows]})


# ═════════════════════════════════════════════════════════════════════════════
#  PATIENT ENDPOINTS — view assigned readings
# ═════════════════════════════════════════════════════════════════════════════

@app.route("/api/my-readings", methods=["GET"])
@require_role("patient")
def my_readings():
    """Patient views only readings assigned to them."""
    db = get_db()
    rows = db.execute(
        "SELECT p.id, p.prediction, p.confidence, p.prob_malignant, p.prob_benign, "
        "p.notes, p.created_at, p.features, "
        "COALESCE(d.full_name, d.username) as doctor_name "
        "FROM predictions p JOIN users d ON p.doctor_id = d.id "
        "WHERE p.patient_id = ? ORDER BY p.created_at DESC",
        (g.user["id"],)).fetchall()
    results = []
    for r in rows:
        d = dict(r)
        # Parse features and add feature analysis
        try:
            vals = json.loads(d["features"])
            z_scores = (np.array(vals) - POP_MEAN) / (POP_STD + 1e-9)
            d["feature_analysis"] = [
                {"name": FEATURE_NAMES[i], "value": round(vals[i], 6),
                 "z_score": round(float(z_scores[i]), 3),
                 "status": "high" if z_scores[i] > 1.0 else ("low" if z_scores[i] < -1.0 else "normal")}
                for i in range(len(vals))
            ]
        except Exception:
            d["feature_analysis"] = []
        del d["features"]  # don't send raw array
        results.append(d)
    return jsonify({"readings": results, "total": len(results)})


# ═════════════════════════════════════════════════════════════════════════════
#  ADMIN ENDPOINTS
# ═════════════════════════════════════════════════════════════════════════════

@app.route("/api/admin/model-comparison", methods=["GET"])
@require_role("admin")
def model_comparison():
    return jsonify({"models": NOTEBOOK_MODELS})


@app.route("/api/admin/feature-importance", methods=["GET"])
@require_role("admin")
def feature_importance():
    return jsonify({
        "model": "Random Forest (n_estimators=100)",
        "features": [{"name": n, "importance": round(v, 4)} for n, v in FEATURE_IMPORTANCE],
    })


@app.route("/api/admin/dataset-info", methods=["GET"])
@require_role("admin")
def dataset_info():
    return jsonify(DATASET_INFO)


@app.route("/api/admin/predictions", methods=["GET"])
@require_role("admin")
def admin_predictions():
    db = get_db()
    rows = db.execute(
        "SELECT p.id, p.prediction, p.confidence, p.prob_malignant, p.prob_benign, "
        "p.patient_name, p.notes, p.created_at, "
        "COALESCE(d.full_name, d.username) as doctor_name, "
        "COALESCE(pat.full_name, p.patient_name, 'Unassigned') as assigned_patient "
        "FROM predictions p "
        "JOIN users d ON p.doctor_id = d.id "
        "LEFT JOIN users pat ON p.patient_id = pat.id "
        "ORDER BY p.created_at DESC LIMIT 200").fetchall()
    return jsonify({
        "predictions": [dict(r) for r in rows],
        "total": db.execute("SELECT COUNT(*) FROM predictions").fetchone()[0],
    })


@app.route("/api/admin/users", methods=["GET"])
@require_role("admin")
def admin_users():
    db = get_db()
    rows = db.execute(
        "SELECT u.id, u.username, u.role, u.full_name, u.created_at, "
        "(SELECT COUNT(*) FROM predictions p WHERE p.doctor_id = u.id) as predictions_made, "
        "(SELECT COUNT(*) FROM predictions p WHERE p.patient_id = u.id) as readings_received "
        "FROM users u ORDER BY u.role, u.created_at").fetchall()
    return jsonify({"users": [dict(r) for r in rows]})


@app.route("/api/admin/stats", methods=["GET"])
@require_role("admin")
def admin_stats():
    db = get_db()
    total_pred = db.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
    total_users = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    total_doctors = db.execute("SELECT COUNT(*) FROM users WHERE role='doctor'").fetchone()[0]
    total_patients = db.execute("SELECT COUNT(*) FROM users WHERE role='patient'").fetchone()[0]
    mal_pred = db.execute("SELECT COUNT(*) FROM predictions WHERE prediction='Malignant'").fetchone()[0]
    ben_pred = db.execute("SELECT COUNT(*) FROM predictions WHERE prediction='Benign'").fetchone()[0]
    avg_conf = db.execute("SELECT AVG(confidence) FROM predictions").fetchone()[0] or 0
    return jsonify({
        "total_predictions": total_pred, "total_users": total_users,
        "total_doctors": total_doctors, "total_patients": total_patients,
        "malignant_predictions": mal_pred, "benign_predictions": ben_pred,
        "avg_confidence": round(avg_conf, 2),
    })


# ═════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print(f"Model    : {type(model).__name__} (best_breast_cancer_model.pkl)")
    print(f"Features : {len(FEATURE_NAMES)}")
    print(f"Database : {DB_PATH}")
    print(f"Server   : http://localhost:5000")
    print(f"\nRoles: admin, doctor, patient")
    print(f"\nDefault accounts:")
    print(f"  admin    / admin123    (Admin)")
    print(f"  enes     / enes123     (Admin)")
    print(f"  doctor   / doctor123   (Doctor)")
    print(f"  doctor2  / doctor123   (Doctor)")
    print(f"  patient1 / patient123  (Patient)")
    print(f"  patient2 / patient123  (Patient)")
    app.run(host="0.0.0.0", port=5000, debug=True)
