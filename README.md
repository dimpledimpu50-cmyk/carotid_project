# 🫀 CarotidAI Website

Explainable Multi-Model AI for Carotid Artery Blockage Detection
RNS Institute of Technology · CSE Department · 2026

---

## Architecture

```
[User Browser]
     ↓  Upload image
[Flask Website]  ←── runs on your laptop (localhost:5000)
     ↓  POST /predict  (image + doppler values)
[Google Colab]   ←── your notebook with trained models
     ↓  ngrok tunnel (public HTTPS URL)
[FastAPI inside Colab]  ←── runs inference, returns JSON + base64 images
```

---

## Setup (Two Parts)

### PART 1 — Colab Side (do this first)

1. Open your existing Colab notebook
2. Run all cells **S1 → S15** and **D1 → D10** as normal
3. Add a new cell at the very bottom
4. Copy-paste the entire contents of `COLAB_API_CELL.py` into that cell
5. Replace `YOUR_NGROK_AUTH_TOKEN_HERE` with your token from:
   👉 https://dashboard.ngrok.com/get-started/your-authtoken
6. Run the cell — you will see output like:
   ```
   ✅ CarotidAI API is LIVE!
   🌐 Public URL: https://abc123.ngrok-free.app
   ```
7. **Copy that URL** — you need it for Part 2

### PART 2 — Flask Website (your laptop)

```bash
# 1. Go into website folder
cd carotid_website

# 2. Install dependencies (very lightweight — only Flask!)
pip install -r requirements.txt

# 3. Edit .env — paste your Colab ngrok URL
#    Open .env and replace the placeholder:
#    COLAB_API_URL=https://abc123.ngrok-free.app

# 4. Start the Flask server
python app.py

# 5. Open browser at:
#    http://localhost:5000
```

---

## Pages

| Page | URL | Description |
|------|-----|-------------|
| Analyze | `/` | Upload image, enter patient info + Doppler values |
| Results | `/predict` | Segmentation overlay, Grad-CAM, all metrics |
| Dashboard | `/dashboard` | Charts, KPI cards, recent patients table |
| History | `/history` | Full patient record list with delete |

---

## Important Notes

- **Keep Colab running** — the ngrok tunnel closes when Colab disconnects
- **Free ngrok** gives you a new URL each time — update `.env` when you restart
- Patient history is saved in `patient_history.json` locally
- The website has **zero ML dependencies** — all models run on Colab's GPU

---

## Team

| Member | Role |
|--------|------|
| N Rachana | U-Net artery segmentation |
| Meghana M | Doppler blood flow analysis |
| Manasvi B | Plaque detection & stenosis estimation |
| Dimple KB | Severity classification & risk prediction |

Guide: Mr. Manjunath GS, Assistant Prof., Dept. of CSE, RNSIT
