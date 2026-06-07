# Todo App

A full-stack Todo application with FastAPI backend (SQLite) and React frontend.

## Features

- **Add tasks** — Create new todo items
- **Mark complete** — Toggle task completion status
- **Delete tasks** — Remove tasks from the list
- **Persistent storage** — SQLite database

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy, SQLite
- **Frontend:** React
- **Testing:** pytest (API tests), Playwright (E2E tests)

## Quick Start

### Backend

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

API available at `http://localhost:8000/api/todos`

### Frontend

```bash
cd frontend
npm install
npm start
```

React dev server at `http://localhost:3000`

### Production (served from FastAPI)

```bash
cd frontend && npm run build && cd ..
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Visit `http://localhost:8000`

## Testing

### Backend API Tests

```bash
pip install -r requirements-dev.txt
pytest tests/test_api.py -v
```

### Playwright E2E Tests

```bash
pip install -r requirements-dev.txt
playwright install chromium
pytest tests/test_e2e.py -v
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/todos` | List all todos |
| POST | `/api/todos` | Create a todo |
| GET | `/api/todos/{id}` | Get a single todo |
| PATCH | `/api/todos/{id}` | Update a todo |
| DELETE | `/api/todos/{id}` | Delete a todo |
