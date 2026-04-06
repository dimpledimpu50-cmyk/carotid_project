# ============================================================
# app.py — Flask Backend
# Calls Colab API for ML inference, handles patient history
# ============================================================
import os, json, uuid, requests
from datetime import datetime
from flask import (Flask, render_template, request,
                   jsonify, redirect, url_for)
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "carotid_ai_secret_2026"

UPLOAD_FOLDER = "uploads"
HISTORY_FILE  = "patient_history.json"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ── Colab API URL — set in .env file ─────────────────────────
COLAB_API_URL = os.environ.get("COLAB_API_URL", "").rstrip("/")

ALLOWED = {"png", "jpg", "jpeg", "bmp"}

def allowed(fname):
    return "." in fname and fname.rsplit(".", 1)[1].lower() in ALLOWED

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE) as f:
            return json.load(f)
    return []

def save_history(records):
    with open(HISTORY_FILE, "w") as f:
        json.dump(records, f, indent=2)

# ── Routes ───────────────────────────────────────────────────
@app.route("/")
def index():
    colab_ok = bool(COLAB_API_URL)
    return render_template("index.html", colab_ok=colab_ok,
                           colab_url=COLAB_API_URL)

@app.route("/predict", methods=["POST"])
def predict():
    if not COLAB_API_URL:
        return render_template("index.html", colab_ok=False,
                               error="No Colab API URL set. Add it to .env file.")

    if "image" not in request.files or request.files["image"].filename == "":
        return redirect(url_for("index"))

    file = request.files["image"]
    if not allowed(file.filename):
        return render_template("index.html", colab_ok=True,
                               error="Invalid file type. Use PNG, JPG, or BMP.")

    # Forward image + form data to Colab API
    try:
        resp = requests.post(
            f"{COLAB_API_URL}/predict",
            files={"image": (file.filename, file.read(), file.content_type)},
            data={
                "psv": request.form.get("psv", 120.0),
                "edv": request.form.get("edv", 40.0),
            },
            timeout=120
        )
        resp.raise_for_status()
        results = resp.json()
    except requests.exceptions.ConnectionError:
        return render_template("index.html", colab_ok=False,
                               error="Cannot reach Colab API. Is your Colab notebook running?")
    except requests.exceptions.Timeout:
        return render_template("index.html", colab_ok=True,
                               error="Colab API timed out. Try again.")
    except Exception as e:
        return render_template("index.html", colab_ok=True,
                               error=f"API error: {str(e)}")

    if "error" in results:
        return render_template("index.html", colab_ok=True,
                               error=results["error"])

    # Save to history (no image b64 — too large to store)
    patient_name = request.form.get("patient_name", "Unknown")
    patient_id   = request.form.get("patient_id",
                                    f"PT-{uuid.uuid4().hex[:6].upper()}")
    record = {
        "id":           uuid.uuid4().hex,
        "patient_name": patient_name,
        "patient_id":   patient_id,
        "timestamp":    datetime.now().strftime("%Y-%m-%d %H:%M"),
        **{k: v for k, v in results.items()
           if k not in ("overlay_b64", "gradcam_b64")}
    }
    history = load_history()
    history.insert(0, record)
    save_history(history)

    return render_template("result.html",
                           results=results,
                           patient_name=patient_name,
                           patient_id=patient_id,
                           timestamp=record["timestamp"])

@app.route("/dashboard")
def dashboard():
    history = load_history()
    total    = len(history)
    severe   = sum(1 for r in history if r.get("severity") == "Severe")
    moderate = sum(1 for r in history if r.get("severity") == "Moderate")
    mild     = sum(1 for r in history if r.get("severity") == "Mild")
    high_risk= sum(1 for r in history if r.get("risk_tier") == "High Risk")
    avg_st   = round(sum(r.get("stenosis_pct", 0) for r in history)/total, 1) if total else 0
    avg_risk = round(sum(r.get("risk_score",   0) for r in history)/total, 1) if total else 0

    stats = dict(total=total, severe=severe, moderate=moderate,
                 mild=mild, high_risk=high_risk,
                 avg_stenosis=avg_st, avg_risk=avg_risk)

    recent = history[:10][::-1]
    chart_data = {
        "labels":   [r["patient_id"] for r in recent],
        "stenosis": [r.get("stenosis_pct", 0) for r in recent],
        "risk":     [r.get("risk_score",   0) for r in recent],
    }
    return render_template("dashboard.html", stats=stats,
                           chart_data=json.dumps(chart_data),
                           history=history[:6])

@app.route("/history")
def history_page():
    records = load_history()
    return render_template("history.html", records=records)

@app.route("/history/delete/<record_id>", methods=["POST"])
def delete_record(record_id):
    records = [r for r in load_history() if r["id"] != record_id]
    save_history(records)
    return redirect(url_for("history_page"))

@app.route("/api/health")
def api_health():
    """Check if Colab API is reachable."""
    if not COLAB_API_URL:
        return jsonify({"status": "no_url"})
    try:
        r = requests.get(f"{COLAB_API_URL}/health", timeout=5)
        return jsonify(r.json())
    except Exception:
        return jsonify({"status": "unreachable"})

if __name__ == "__main__":
    print(f"\n🫀 CarotidAI Flask Server")
    print(f"   Colab API URL : {COLAB_API_URL or '⚠️  NOT SET — add to .env'}")
    print(f"   Open browser  : http://localhost:5000\n")
    app.run(debug=True, port=5000)
