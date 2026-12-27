# booksapi

A Python backend application built with [PyNest](https://pypi.org/project/pynest-framework/).

## Requirements

- Python 3.11 or later
- pip

## Install

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the application and development tools:

```bash
python -m pip install -e ".[dev]"
```

## Run

```bash
uvicorn booksapi.main:app --reload --app-dir src
```

Open <http://127.0.0.1:8000/> for the starter route and <http://127.0.0.1:8000/docs> for interactive API documentation.
Open <http://127.0.0.1:8000/health/db> to run a live MongoDB ping. A successful response is `{"database":"connected"}`; connection or authentication problems return an error.

Set `DATABASE_URL` in `.env` to your MongoDB connection string. Start Uvicorn from this `booksapi` directory so PyNest can find `.env`:

```powershell
uvicorn booksapi.main:app --reload --app-dir src
```

## Routes

- `GET /` - starter greeting
- `GET /users/` - list users
- `POST /users/` - add a user
- `GET /products/` - list sample products
- WebSocket `/auth` - auth-related socket events
- WebSocket `/chat` - join a room and send a chat message

### Authenticate a WebSocket connection

1. Get an `access_token` from `POST /auth/login`.
2. Set an `Authorization` handshake header in your WebSocket test client:

```text
Authorization: Bearer <access_token>
```

The server validates the token before accepting the connection. An `access_token` cookie is also supported. After authentication, `WebSocketManager.emit_to_user(...)` can deliver events to that socket. Configure `JWT_SECRET` before using the auth endpoints.

## Test

```bash
pytest
```

## Project structure

```text
src/booksapi/
├── auth/
│   ├── auth_controller.py
│   ├── auth_service.py
│   ├── auth_module.py
│   └── gateways/auth_gateway.py
├── chat/
│   ├── chat_service.py
│   ├── chat_module.py
│   └── chat_gateway.py
├── websocket/
│   ├── websocket_module.py
│   └── websocket_manager.py
├── users/
├── database/
├── config/
├── app_module.py
└── main.py
```

Feature modules register their own gateways as providers. `websocket/` re-exports PyNest's shared module and manager. PyNest's FastAPI integration handles the WebSocket transport, so booksapi does not define a separate adapter.
