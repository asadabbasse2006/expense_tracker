# Smart Expense Tracker (ExpenseFlow)

A full-stack personal expense management web application built with **Flask (Python)** and **React (Vite + Chart.js)**, tested with **Pytest** & **Ruff**, automated with **GitHub Actions CI/CD**, and deployed on **Vercel**.

## Tech Stack

- **Frontend:** React 19, Vite, Chart.js (`react-chartjs-2`), Lucide Icons, CSS3
- **Backend:** Flask 3.1, Flask-CORS, SQLite3 (`api/index.py` Vercel Python Serverless Runtime)
- **Quality & CI/CD:** Pytest, Ruff Linter, GitHub Actions (parallel test jobs + pip/npm caching + Vercel deployment & live smoke check)

## Features

- Add, edit, and delete daily expense transactions with strict Decimal validation
- Categorize spending across 7 categories (`Food`, `Transport`, `Shopping`, `Bills`, `Entertainment`, `Healthcare`, `Other`)
- Monthly dashboard summary cards (Total Spending, Total Transactions, Average Expense, Top Category)
- Interactive category spending breakdown bar chart
- Real-time search, category filter, and month filter

## Local Development

### Run Backend
```bash
pip install -r backend/requirements.txt
python -m backend.app
```

### Run Frontend
```bash
cd frontend
npm install
npm run dev
```

### Run Linter & Tests
```bash
ruff check api backend tests
pytest -v
```

## Vercel Deployment

Configured via `vercel.json` and `api/index.py`:
- Static Vite React frontend builds into `frontend/dist`
- `/api/*` requests route to the Flask serverless entrypoint in `api/index.py`
- Live URL is recorded in `DEPLOYMENT_URL.txt`
