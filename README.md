# 🎓 MHT CET College Predictor AI

> Predict your **Safe / Moderate / Reach** engineering colleges for MHT CET 2025 — based on official CAP Round I & II cutoffs.

[![Frontend](https://img.shields.io/badge/Frontend-Cloudflare%20Pages-orange?logo=cloudflare)](https://collegepredictor.pages.dev)
[![Backend](https://img.shields.io/badge/Backend-Render-blueviolet?logo=render)](https://collegepredictor-api.onrender.com)
[![API Docs](https://img.shields.io/badge/API-Swagger%20UI-green?logo=fastapi)](https://collegepredictor-api.onrender.com/docs)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📸 Screenshots

> _Enter your percentile or rank → instantly see Safe / Moderate / Reach colleges_

| Search Form | Results |
|---|---|
| ![Search](.github/screenshots/search.png) | ![Results](.github/screenshots/results.png) |

---

## ✨ Features

- 🎯 **Percentile & Rank** prediction modes
- 📊 **Safe / Moderate / Reach** classification with margin display
- 🔄 **CAP Round I & CAP Round II** support
- 🏫 **353 colleges** · **55,000+ cutoff rows** from official PDFs
- 📍 **Region filter** — Pune, Mumbai, Nashik, Nagpur, Aurangabad, Amravati, Konkan
- 🏛️ **College Type filter** — Government, Private, Autonomous, Aided, Deemed, Minority
- 🎓 **All categories** — OPEN, OBC, SC, ST, EWS, SEBC, NT1-3, VJ, TFWS, Defence, PWD
- 🪑 **Seat Type filter** — State Level, Home University, Other University
- 🌿 **Branch filter** — 100+ branches
- 🌙 **Dark mode** with system preference detection
- 📱 **Fully responsive** — works on mobile, tablet, desktop
- ⚡ **Fast** — single API call loads all filters, results in milliseconds

---

## 🏗️ Architecture

```
GitHub
    │
    ├──────────────────────────┐
    ▼                          ▼
Cloudflare Pages           Render.com
(React + Vite + Tailwind)  (FastAPI + SQLite)
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite 8, TailwindCSS 3, Framer Motion |
| Backend | FastAPI, Uvicorn, Pydantic |
| Database | SQLite (read-only, committed to repo) |
| Hosting | Cloudflare Pages (frontend) + Render (backend) |

---

## 🚀 Quick Start — Local Development

### Prerequisites

- Python 3.11+
- Node.js 20+

### 1. Clone the repository

```bash
git clone https://github.com/omsn1528/CollegePredictorAI.git
cd CollegePredictorAI
```

### 2. Start the Backend

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Activate (Linux/macOS)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn api.main:app --reload
```

Backend runs at: [http://localhost:8000](http://localhost:8000)  
Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)

### 3. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: [http://localhost:5173](http://localhost:5173)

---

## 📡 API Reference

### `GET /`
Health check — returns status and total cutoff record count.

### `GET /filters`
Returns all dropdown data in a single call:
- Categories (OPEN, OBC, SC, ST, EWS, SEBC, NT1-3, VJ, DEFENCE, TFWS, PWD, ORPHAN, MI)
- Seat Types
- CAP Rounds (I, II)
- Branches
- Regions
- College Types

### `POST /predict`
Main prediction endpoint.

**Request:**
```json
{
  "method": "percentile",
  "value": 92.5,
  "category": "OPEN",
  "seat_type": "Any",
  "stage": "I",
  "branch": "Computer Engineering",
  "region": "Pune Region",
  "college_type": "Government"
}
```

**Response:**
```json
{
  "total": 42,
  "shown": 42,
  "results": [
    {
      "college_name": "College of Engineering, Pune",
      "branch_name": "Computer Engineering",
      "cutoff_pct": 91.23,
      "chance": "Safe",
      "margin": 1.27,
      ...
    }
  ]
}
```

Full interactive documentation at `/docs` (Swagger UI).

---

## 🌐 Deployment

### Frontend → Cloudflare Pages

1. Go to [Cloudflare Pages](https://pages.cloudflare.com)
2. Connect GitHub → select `CollegePredictorAI`
3. Framework: **Vite**
4. Build command: `cd frontend && npm run build`
5. Output directory: `frontend/dist`
6. Add environment variable:
   ```
   VITE_API_BASE_URL = https://your-render-app.onrender.com
   ```

### Backend → Render

1. Go to [Render.com](https://render.com) → New Web Service
2. Connect GitHub → select `CollegePredictorAI`
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables:
   ```
   CORS_ORIGINS = https://your-app.pages.dev
   DATABASE_PATH = database/college.db
   ```

---

## 📂 Project Structure

```
CollegePredictorAI/
├── api/
│   ├── main.py          # FastAPI application, all endpoints
│   ├── filters.py       # Category → seat code mapping
│   └── models.py        # Pydantic models
├── database/
│   └── college.db       # SQLite database (353 colleges, 55k+ cutoffs)
├── frontend/
│   ├── src/
│   │   ├── components/  # UI components (Dropdown, ResultCard, etc.)
│   │   ├── pages/       # Page components
│   │   ├── services/    # API client (axios)
│   │   ├── context/     # Theme context
│   │   └── styles/      # Global CSS
│   ├── public/
│   │   └── _redirects   # Cloudflare Pages SPA routing
│   └── vite.config.js
├── scripts/             # Data import scripts (dev only)
├── render.yaml          # Render deployment config
├── requirements.txt     # Python dependencies (production)
└── README.md
```

---

## 📊 Database

| Table | Rows | Description |
|---|---|---|
| `colleges` | 353 | College metadata (name, type, region, autonomous, minority, website) |
| `cutoffs` | 55,265 | CAP cutoff rows (Round I: 30,786, Round II: 24,479) |

Data sourced from official **MHT CET 2025 CAP Round I & II** PDFs published by the State CET Cell, Maharashtra.

---

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first.

---

## 📄 License

[MIT](LICENSE) © 2025 omsn1528
