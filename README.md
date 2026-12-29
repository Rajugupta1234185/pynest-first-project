# Books API

A small but complete PyNest reference application. It demonstrates MongoDB-backed accounts and personal book libraries, bearer-token authentication, OpenAPI documentation, HTTP and WebSocket guards, shared WebSocket services, input validation, and rate limiting.

## Requirements

- Python 3.11 or later
- Docker Compose, or a MongoDB server you can access
- pip

## Install

Create and activate a virtual environment from this directory:

```bash
python -m venv .venv
```

PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the PyNest wheel bundled with this reference project, then install Books API and its development dependencies:

```bash
python -m pip install vendor/pynest_framework-0.1.2-py3-none-any.whl
python -m pip install -e ".[dev]"
```

The matching source tarball is also in `vendor/`. The editable project install requests PyNest's MongoDB extra.

## Start MongoDB and the API

Start the included local MongoDB service:

```bash
docker compose up -d
```

Copy `.env.example` to `.env`. Its default `DATABASE_URL` points to the local service; set `JWT_SECRET` to a private random value before using the API outside local development. Then run:

```bash
uvicorn booksapi.main:app --reload --app-dir src
```

The API is at <http://127.0.0.1:8000>. Swagger UI is at <http://127.0.0.1:8000/docs>, ReDoc at <http://127.0.0.1:8000/redoc>, and the OpenAPI document at <http://127.0.0.1:8000/openapi.json>. Swagger groups operations under Authentication, Account, Books, and Health and includes summaries, descriptions, parameters, request schemas, response descriptions, and bearer-token authorization for protected operations.

## First API calls

Register an account:

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Ada Lovelace","email":"ada@example.com","password":"correct-horse-battery-staple"}'
```

The response includes `access_token` and `refresh_token`. Sign in later with `POST /auth/login`. For Swagger, click **Authorize** and enter the access token. Protected endpoints require the access token as `Authorization: Bearer <access_token>`; a refresh token is only for `POST /auth/refresh`.

Add a book to the signed-in user's library:

```bash
curl -X POST http://127.0.0.1:8000/books/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Dune","author":"Frank Herbert","tags":["science fiction"],"status":"want_to_read"}'
```

Each book is stored with the authenticated user's ID. List, update, and delete operations always scope the database query to that owner, so another user's book ID does not reveal or change the record.

## HTTP endpoints

| Tag | Method and path | Purpose |
| --- | --- | --- |
| Authentication | `POST /auth/register` | Create an account and issue tokens. |
| Authentication | `POST /auth/login` | Verify credentials and issue tokens. Limited to five requests per minute per client. |
| Authentication | `POST /auth/refresh` | Rotate a valid refresh token. |
| Account | `GET /users/me/` | Read the authenticated user's profile. |
| Account | `PATCH /users/me/` | Update the authenticated user's display name. |
| Books | `POST /books/` | Add a book to the authenticated user's library. |
| Books | `GET /books/` | List owned books with optional `q`, `status`, `skip`, and `limit` filters. |
| Books | `GET /books/stats/summary` | Count owned books by reading status. |
| Books | `GET /books/{book_id}` | Read one owned book. |
| Books | `PATCH /books/{book_id}` | Update selected fields on one owned book. |
| Books | `DELETE /books/{book_id}` | Delete one owned book. |
| Health | `GET /` | Check that the API is responding. |
| Health | `GET /health/db` | Ping MongoDB and report database connectivity. |

Book statuses are `want_to_read`, `reading`, and `finished`. Book list `limit` must be between 1 and 100. Search checks titles, authors, and tags. `GET /books/` returns `items`, `total`, `skip`, and `limit` for straightforward pagination.

The default `RateLimitGuard` is registered globally in `main.py` with an in-memory limit of 100 requests per 60 seconds per client. Route-level `@Throttle` policies add narrower limits. Memory counters are per process; use `pynest g ratelimit --redis` and configure the shared Redis URL for multi-process deployments.

## WebSockets

- `ws://127.0.0.1:8000/auth` requires a valid access token in the handshake `Authorization` header, an `access_token` cookie, or the `access_token` query parameter. It supports `ping` and `send_message`.
- `ws://127.0.0.1:8000/chat` supports `join_room`, `leave_room`, `list_rooms`, `typing`, and `send_message`. Messages and typing status are broadcast through the shared `WebSocketManager` to clients in that room.

PyNest registers the gateway routes from their feature modules. `WebSocketModule` exports one application-scoped manager that auth and chat services can inject. See the module code under `src/booksapi/websocket`, `src/booksapi/auth/gateways`, and `src/booksapi/chat` for the wiring.

The browser WebSocket Playground is enabled through that shared module at <http://127.0.0.1:8000/websocket/>. It discovers `/auth` and `/chat` plus their subscribed events automatically. Use `/chat` to try the room and chat events directly from the browser. To connect to `/auth`, open **Query parameters & authentication**, choose **Token in query parameter**, set the parameter name to `access_token`, and paste the access token returned by login. Browser WebSocket APIs cannot set arbitrary handshake headers. Query tokens can appear in access logs, so this API accepts only short-lived access tokens here; do not put refresh tokens in the URL.

For example, select `/chat`, connect, then send these frames from the event composer:

```json
{"room":"books","message":"Hello from the playground"}
```

Choose `join_room` with `{"room":"books"}` first. Then try `list_rooms` with `{}`, `typing` with `{"room":"books","is_typing":true}`, `send_message` with the room and message payload, and `leave_room` with `{"room":"books"}`. The playground wraps each payload using PyNest's existing `{"event":"...","data":{...}}` protocol and displays replies and room broadcasts in the event console.

## Test

```bash
pytest
```

The tests cover book ownership and service rules plus OpenAPI route metadata without requiring a running MongoDB server.

## Project structure

```text
src/booksapi/
|-- auth/
|   |-- dto/
|   |-- gateways/
|   |-- account_controller.py
|   |-- auth_controller.py
|   |-- auth_service.py
|   |-- auth_websocket_guard.py
|   `-- jwt_auth_guard.py
|-- books/
|   |-- book_dto.py
|   |-- books_controller.py
|   |-- books_module.py
|   |-- books_repository.py
|   `-- books_service.py
|-- chat/
|-- config/
|-- database/
|-- ratelimit/
|-- users/
|-- websocket/
|-- app_module.py
|-- main.py
`-- validation.py
```
