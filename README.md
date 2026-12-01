# DHANADISHA

**Tagline:** *Smart Financial Learning. Stronger Rural Futures.*

An integrated, personalised financial literacy and household financial resilience platform designed for farmers, agricultural labourers, and rural households in India.

---

## 1. Project Folder Structure

```
DHANADISHA/
├── frontend/
│   ├── public/
│   │   ├── icon.svg               # DHANADISHA plant + growth + coin emblem
│   │   ├── manifest.json          # PWA install manifest
│   │   └── sw.js                  # Service worker for offline learning cache
│   ├── src/
│   │   ├── assets/
│   │   │   └── DhanadishaLogo.jsx
│   │   ├── components/
│   │   │   ├── AudioPlayer.jsx    # Web Speech API Text-to-Speech
│   │   │   ├── FinancialCalendarPanel.jsx
│   │   │   ├── Layout.jsx         # Desktop sidebar + mobile bottom nav & drawer
│   │   │   └── VoiceInputButton.jsx # Web Speech API Speech-to-Text
│   │   ├── context/
│   │   │   └── AppContext.jsx
│   │   ├── modules/
│   │   │   ├── BankingSchemes.jsx # Banking guide, Gov schemes & SchemeBridge
│   │   │   ├── FraudShield.jsx    # Scam analyzer, quiz, safety & 1930 guide
│   │   │   ├── FutureShock.jsx    # 6 interactive rural financial simulations
│   │   │   ├── LearnFinance.jsx   # 12 categories, quizzes & adaptive remedial flow
│   │   │   ├── LoanLens.jsx       # EMI calculator & 3-offer comparison
│   │   │   ├── MyProgress.jsx     # Initial vs Final assessment & topic chart
│   │   │   ├── SavingsPlanner.jsx # Multi-goal tracker, Emergency Fund & habits
│   │   │   ├── SmartBudget.jsx    # Monthly & seasonal harvest waiting-period planner
│   │   │   └── VoiceSaathi.jsx    # Multilingual AI + local fallback Q&A assistant
│   │   ├── pages/
│   │   │   ├── FinancialProfile.jsx # Profile editor, Health Check & Reports Centre
│   │   │   ├── HomeDashboard.jsx
│   │   │   ├── Onboarding.jsx     # 7-step onboarding + Sample Household Demo toggle
│   │   │   └── SettingsPage.jsx   # 23 languages, text size, contrast, privacy/delete
│   │   ├── services/
│   │   │   ├── api.js
│   │   │   └── localCalculators.js
│   │   ├── translations/
│   │   │   ├── languages.js       # English + 22 scheduled Indian languages
│   │   │   ├── en.js              # Complete English strings
│   │   │   ├── kn.js              # Complete Kannada (ಕನ್ನಡ) strings
│   │   │   ├── hi.js              # Hindi (हिन्दी) core strings
│   │   │   ├── mr.js              # Marathi (मराठी) core strings
│   │   │   └── index.js
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── vite.config.js
├── backend/
│   ├── ai/
│   │   └── assistant.py           # Voice Saathi (Gemini/fallback) & FraudShield analyzer
│   ├── calculations/
│   │   └── engine.py              # Budget, seasonal cashflow, savings, EMI, health score, simulations
│   ├── routers/
│   │   ├── assessments.py
│   │   ├── assistant.py
│   │   ├── budget.py
│   │   ├── calendar_reminders.py
│   │   ├── deps.py
│   │   ├── fraud.py
│   │   ├── learning.py
│   │   ├── loans.py
│   │   ├── profiles.py
│   │   ├── savings.py
│   │   ├── schemes.py
│   │   └── simulations.py
│   ├── services/
│   │   └── seed.py                # Auto-seeds modules, questions, schemes & Sample Household
│   ├── database.py
│   ├── main.py
│   ├── models.py                  # 19 SQLite tables via SQLAlchemy
│   ├── requirements.txt
│   └── schemas.py                 # Pydantic v2 validation schemas
├── data/
│   └── lessons/
│       └── lessons_seed.json      # Bilingual EN & KN lesson content across 12 categories
├── tests/
│   ├── test_api.py
│   └── test_calculations.py
├── .env.example
└── .gitignore
```

---

## 2. Installation Instructions

### Prerequisites
- Python 3.11+ (tested on Python 3.14)
- Node.js 18+ LTS and `npm`

### Backend Setup
```bash
cd DHANADISHA/backend
python -m pip install -r requirements.txt
```

### Frontend Setup
```bash
cd DHANADISHA/frontend
npm install
```

---

## 3. Environment Configuration

Copy `.env.example` to `.env` in the `DHANADISHA/` root directory:

```bash
cp .env.example .env
```

Available variables:
- `GEMINI_API_KEY`: Optional Google Gemini API key for Voice Saathi live AI explanations. If omitted, Voice Saathi automatically uses its built-in rural financial education Q&A engine.
- `DATABASE_URL`: Defaults to `sqlite:///./dhanadisha.db`.
- `ALLOWED_ORIGINS`: Comma-separated CORS origins (`http://localhost:5173,http://127.0.0.1:8000`).

---

## 4. Database Setup

SQLite tables (19 tables including `users`, `household_profiles`, `language_preferences`, `financial_profiles`, `income_records`, `expense_records`, `agricultural_records`, `savings_goals`, `loan_records`, `learning_modules`, `lessons`, `completed_lessons`, `assessment_questions`, `assessment_results`, `quiz_attempts`, `simulation_attempts`, `fraud_exercises`, `reminders`, and `financial_health_reports`) are created and seeded automatically on first launch by `backend/main.py` (`lifespan`).

A fictional **Sample Household** (`demo-household`: Ramesh & Kaveri Gowda, Mandya, Karnataka) is automatically seeded so users can explore the platform immediately without entering personal data.

---

## 5. Commands to Run the Application

### Development Mode (Two Terminals)

1. **Start the FastAPI backend** (port `8000`):
```bash
cd DHANADISHA/backend
python -m uvicorn main:app --reload --port 8000
```

2. **Start the React + Vite frontend** (port `5173`, proxies `/api` to `http://127.0.0.1:8000`):
```bash
cd DHANADISHA/frontend
npm run dev
```

Open `http://localhost:5173` in your browser.

### Single-Server Production Mode
Build the frontend first and FastAPI will serve `frontend/dist` automatically on port `8000`:
```bash
cd DHANADISHA/frontend
npm run build
cd ../backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

---

## 6. API Documentation

Once the backend is running, interactive OpenAPI/Swagger documentation is available at:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

Key endpoints (all user-scoped endpoints accept `X-Client-Token` header without requiring login):
- `GET /api/health` — Service health check
- `GET /api/profile`, `POST /api/profile/onboarding`, `PUT /api/profile`, `PUT /api/profile/language`, `DELETE /api/profile`
- `GET /api/profile/dashboard` — Financial overview, health score breakdown, daily tip, learning stats & alerts
- `GET /api/budget`, `POST/PUT/DELETE /api/budget/incomes`, `POST/PUT/DELETE /api/budget/expenses`, `POST/DELETE /api/budget/agricultural`, `GET /api/budget/report`
- `GET /api/savings`, `POST /api/savings`, `POST /api/savings/{id}/deposit`, `DELETE /api/savings/{id}`
- `GET /api/loans`, `POST /api/loans/calculate`, `POST /api/loans/compare`, `DELETE /api/loans/{id}`
- `GET /api/learning`, `POST /api/learning/lessons/{id}/quiz`, `POST /api/learning/lessons/{id}/complete`
- `GET /api/schemes`, `POST /api/schemes/schemebridge`
- `GET /api/simulations`, `POST /api/simulations/run`
- `GET /api/fraud`, `POST /api/fraud/analyze`, `POST /api/fraud/quiz`
- `GET /api/assessments`, `POST /api/assessments/submit`, `GET/POST /api/assessments/health-check`, `GET /api/assessments/report`
- `GET/POST /api/calendar`, `PATCH /api/calendar/{id}/toggle`, `DELETE /api/calendar/{id}`
- `POST /api/assistant/ask`

---

## 7. Testing Instructions

Run the unit and integration test suite from the `DHANADISHA/` root directory:
```bash
python -m pytest tests -v
```
Tests cover budget calculations, seasonal harvest waiting-period cashflow, savings progress, reducing-balance & zero-interest EMI math, 3-offer loan comparison, financial health score bounds, all 6 FutureShock scenarios, input validation, SQLite persistence, adaptive remedial quizzes, FraudShield, SchemeBridge, and user data deletion.

---

## 8. Deployment Instructions

1. Set environment variables (`DATABASE_URL` or PostgreSQL/SQLite path, `ALLOWED_ORIGINS`, optional `GEMINI_API_KEY`).
2. Build the React frontend (`npm run build` in `frontend/`).
3. Run FastAPI behind Gunicorn/Uvicorn + Nginx or on a PaaS (Render, Railway, Fly.io, or a local district kiosk server):
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```
4. Ensure HTTPS is enabled in production so PWA Service Worker caching and browser microphone Speech-to-Text (`SpeechRecognition`) work on mobile devices.

---

## 9. Features Requiring External Credentials or Further Integration

- **Voice Saathi Cloud LLM Responses**: Requires `GEMINI_API_KEY` in `.env` for open-ended generative AI answers. Without the key, Voice Saathi runs seamlessly using the built-in local rural financial Q&A knowledge base.
- **Full Native Translations Beyond English & Kannada**: Complete end-to-end lessons, quizzes, and UI copy are provided in English (`en`) and Kannada (`kn`), with core UI packs for Hindi (`hi`) and Marathi (`mr`) plus native-script stubs for all 22 scheduled Indian languages. Remaining language files under `frontend/src/translations/` can be populated without structural changes.
- **Browser Speech-to-Text & Text-to-Speech**: Uses standard Web Speech API (`SpeechRecognition` & `speechSynthesis`), which depends on browser/OS regional voice availability and HTTPS on mobile browsers.
- **Live Government Scheme Sync**: Government scheme details are curated for educational use; live eligibility verification requires users to confirm on official `.gov.in` portals or at a bank/CSC.
