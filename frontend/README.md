# AlphaForge Frontend Dashboard

This is a thin React/TypeScript dashboard for the AlphaForge FastAPI backend. It lets users configure research runs, launch backend backtests, inspect metrics, visualize equity and drawdown curves, review portfolio weights, and see generated artifact paths.

The frontend does not calculate financial metrics. The backend remains the source of truth for returns, drawdown, Sharpe, transaction costs, portfolio weights, and artifacts.

## Tech Stack

- React
- TypeScript
- Vite
- Axios
- Recharts
- Tailwind CSS
- Vitest
- React Testing Library

## Local Setup

Start the backend first:

```bash
cd ..
python -m uvicorn alphaforge.api.main:app --host 127.0.0.1 --port 8000
```

Then start the frontend:

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## Environment Variables

Create `.env` from `.env.example` if you want to override the backend URL:

```bash
VITE_API_BASE_URL=http://localhost:8000
```

## Commands

```bash
npm run dev
npm run build
npm run preview
npm run lint
npm run test
```

## Backend API Dependency

The dashboard calls:

- `GET /health`
- `GET /ready`
- `GET /metrics`
- `GET /factors`
- `POST /research/runs`
- `GET /research/runs`
- `GET /research/runs/{run_id}`
- `GET /research/runs/{run_id}/returns`
- `GET /research/runs/{run_id}/weights`
- `GET /research/runs/{run_id}/artifacts`

If the backend is down, the dashboard shows a clear error instead of mock results.

## Docker

From the repository root:

```bash
docker compose up --build
```

Frontend:

```text
http://localhost:3000
```

Backend:

```text
http://localhost:8000/docs
```

## Screenshots

Add screenshots here after running the dashboard locally:

- Dashboard overview
- Research run form
- Results summary
- Run detail page

## Limitations

- Artifact download buttons show paths unless the backend exposes file download URLs.
- Runs execute synchronously through the current FastAPI backend.
- The frontend is intentionally thin and does not implement financial calculations.
