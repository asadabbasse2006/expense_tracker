
# Smart Expense Tracker

A full-stack personal expense management application.

## Technologies

- React
- Flask
- SQLite
- Pytest
- GitHub Actions
- Render

## Features

- Add, edit and delete transactions.
- Categorize expenses.
- Monthly spending summaries.
- Search and filtering.
- Interactive spending charts.
- Automated unit testing.

## Run Backend

pip install -r backend/requirements.txt

python -m backend.app

## Run Frontend

cd frontend

npm install

npm run dev

## Run Tests

pytest -v

## Run Linter

ruff check backend tests

## Build Frontend

cd frontend

npm run build

## Deployment

The application is configured for deployment using Render.
See render.yaml and .github/workflows/ci-cd.yml.
