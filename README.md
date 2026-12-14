# RepoForge — Automated GitHub Repository Creation Connector

A full-stack application that lets users authenticate securely with GitHub OAuth 2.0 and create GitHub repositories directly through a modern React + Tailwind CSS dashboard without manually navigating to GitHub.

## Features

- **GitHub OAuth 2.0 Authentication**: Secure authorization code flow with CSRF `state` verification and `HttpOnly` HMAC-signed session cookies.
- **Encrypted Token Storage**: OAuth access tokens are encrypted at rest with Fernet (`cryptography`) in SQLite and never exposed to the frontend.
- **Dashboard & Profile**: Displays GitHub profile picture, `@username`, connection status, total repository count, and one-click disconnect.
- **Repository Creation Form**:
  - Repository name (required, client & server validation)
  - Optional description
  - Visibility (`Public` / `Private`)
  - Initialize with `README.md` (`auto_init`)
  - `.gitignore` template selector (`Python`, `Node.js`, `Java`, `C++`, `Go`, `Rust`, `Ruby`, `Visual Studio`)
  - License selector (`MIT`, `Apache 2.0`, `GPL 3.0`, `None`)
  - Loading indicator, duplicate submission prevention, and clear GitHub API error handling
- **Post-Creation Actions & History**:
  - Success banner with **Open on GitHub**, **Copy Repository URL**, and **Copy Clone URL**
  - Persistent list of recently created repositories stored in SQLite

## Tech Stack

- **Frontend**: React 18, Vite, Tailwind CSS, Lucide React icons
- **Backend**: Python FastAPI, `httpx`, Pydantic, `cryptography`
- **Database**: SQLite (`./data/connector.db`)

## Project Structure

```text
├── .env.example
├── .gitignore
├── README.md
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   ├── github_client.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   └── routes/
│   │       ├── auth.py
│   │       └── repos.py
│   └── tests/
└── frontend/
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── api/client.js
        ├── utils/validation.js
        └── components/
```

## Setup Instructions

### 1. Create a GitHub OAuth App

1. Go to **GitHub → Settings → Developer settings → OAuth Apps → New OAuth App**.
2. Set:
   - **Application name**: `RepoForge Connector` (or any name)
   - **Homepage URL**: `http://localhost:5173`
   - **Authorization callback URL**: `http://localhost:8000/api/auth/callback`
3. Copy the **Client ID** and generate a **Client Secret**.

### 2. Configure Environment Variables

Copy `.env.example` to `.env` in the repository root and fill in your credentials:

```powershell
Copy-Item .env.example .env
```

Generate a strong `SESSION_SECRET`:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Update `.env`:
- `GITHUB_CLIENT_ID`: Your OAuth App Client ID
- `GITHUB_CLIENT_SECRET`: Your OAuth App Client Secret
- `GITHUB_REDIRECT_URI`: `http://localhost:8000/api/auth/callback`
- `GITHUB_OAUTH_SCOPE`: `repo` (required to create both public and private repositories; use `public_repo` if you only need public repositories)
- `SESSION_SECRET`: Your generated secret string

### 3. Backend Setup & Run (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The backend API runs at `http://localhost:8000`.

### 4. Frontend Setup & Run (React + Vite)

In a new terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. Vite proxies `/api/*` requests to `http://localhost:8000`.

### Production Build (Single Server)

Build the frontend bundle (`frontend/dist`) and serve both API and static UI directly from FastAPI:

```powershell
cd frontend
npm run build
cd ..\backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

When serving from port `8000` only, set `FRONTEND_URL=http://localhost:8000` in `.env`.

## Running Tests

From `backend/`:

```powershell
pytest -v
```

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Service health check |
| `GET` | `/api/auth/login` | Starts GitHub OAuth 2.0 flow |
| `GET` | `/api/auth/callback` | Handles GitHub OAuth callback and creates encrypted session |
| `GET` | `/api/auth/me` | Returns authenticated GitHub profile (never exposes tokens) |
| `POST` | `/api/auth/logout` | Disconnects account and destroys backend session |
| `GET` | `/api/repos/templates` | Lists supported `.gitignore` and license templates |
| `GET` | `/api/repos` | Lists recently created repositories for the user |
| `POST` | `/api/repos` | Creates a repository via `POST https://api.github.com/user/repos` |
