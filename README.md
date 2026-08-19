# 🎓 MHT CET College Predictor AI

> Predict your **Safe / Moderate / Reach** engineering colleges for MHT CET 2025 — based on official CAP Round I & II cutoffs.

[![Frontend](https://img.shields.io/badge/Frontend-Cloudflare%20Pages-orange?logo=cloudflare)](https://collegepredictor.pages.dev)
[![Backend](https://img.shields.io/badge/Backend-Render-blueviolet?logo=render)](https://collegepredictor-api.onrender.com)
[![API Docs](https://img.shields.io/badge/API-Swagger%20UI-green?logo=fastapi)](https://collegepredictor-api.onrender.com/docs)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## website Link : https://collegepredictorai.omnalawade604.workers.dev/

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

[MIT](LICENSE) © 2026 omsn1528
