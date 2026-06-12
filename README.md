# GEO Auditor — Generative Engine Optimization Platform

Audit how AI models (ChatGPT, Gemini, Claude, Perplexity, Copilot) describe your brand vs. competitors. Generate optimization reports with actionable insights.

## Architecture

- **Backend:** FastAPI + SQLAlchemy (async SQLite)
- **LLM Engines:** OpenAI, Anthropic (Claude), Google Gemini
- **Scrapers:** Selenium for Perplexity & Microsoft Copilot
- **Analysis:** Sentiment scoring, mention counting, visibility tracking, recommendation detection
- **Reports:** Jinja2 HTML → WeasyPrint PDF
- **Frontend:** React 18 + Vite + TailwindCSS

## Quick Start

### 1. Install Python Dependencies

```bash
cd /home/trbrwstr/CascadeProjects/geo-auditor
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
cp .env.example .env
# Edit .env and add your API keys:
#   OPENAI_API_KEY=
#   ANTHROPIC_API_KEY=
#   GOOGLE_API_KEY=
```

### 3. Build Frontend

```bash
cd frontend
npm install
npm run build
cd ..
```

### 4. Run Server

```bash
uvicorn backend.main:app --reload --port 8000
```

### 5. Open App

Visit `http://127.0.0.1:8000`.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/audits` | Create a new audit |
| POST | `/api/audits/{id}/run` | Execute the audit |
| GET | `/api/audits` | List all audits |
| GET | `/api/audits/{id}` | Get audit detail with analysis |
| GET | `/api/audits/{id}/breakdown` | Get score breakdown |
| POST | `/api/audits/{id}/report` | Generate PDF report |
| GET | `/api/reports/{filename}` | Download PDF |
| DELETE | `/api/audits/{id}` | Delete audit |

## GEO Score Breakdown

- **Visibility (0-25):** How early/prominently your brand appears
- **Sentiment (0-25):** Positive/negative tone in AI responses
- **Recommendations (0-25):** Frequency of explicit AI recommendations
- **Authority (0-25):** Brand strength relative to competitors
- **Keyword Alignment (0-25):** Target keyword association with your brand

## Notes

- Selenium scrapers require Chrome/Chromium installed.
- Scrapers are best-effort; Perplexity and Copilot may block automation.
- LLM APIs require valid keys. The system gracefully skips unavailable engines.
