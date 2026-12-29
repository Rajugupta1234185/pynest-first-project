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

Install the locally built PyNest wheel included with this project, then install the application and development tools:

```bash
python -m pip install vendor/pynest_framework-0.1.1-py3-none-any.whl
python -m pip install -e ".[dev]"
```

The wheel includes the `pynest g ratelimit` generator. The matching source distribution is also included in `vendor/` for source installs or rebuilding.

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

1. Sign in with `POST http://127.0.0.1:8000/auth/login` and copy the response's `access_token`. The `refresh_token` is not accepted by the WebSocket guard.
2. In Postman, create a **WebSocket Request** and connect to `ws://127.0.0.1:8000/auth`.
3. In the request's **Headers** tab, add this handshake header:

```text
Authorization: Bearer <access_token>
```

Do not put the token in the URL. `AuthWebSocketGuard` validates the bearer access token before the server accepts the connection; an `access_token` cookie is also supported. Once connected, `/auth` accepts JSON event messages such as:

```json
{"event":"send_message","data":{"text":"hello"}}
```

The response event is `message_received`. Configure `JWT_SECRET` before using the auth endpoints.

### WebSocket modules and manager

PyNest registers each `@WebSocketGateway` as a WebSocket route. The Books API's `WebSocketModule` (`websocket/websocket_module.py`) imports PyNest's infrastructure module and exports the shared `WebSocketManager`. Feature modules that need sockets import this module and provide their own gateways. `AuthGateway` associates an authenticated socket with its user, while services and gateways can inject `WebSocketManager` to send events to a user, room, or all connected sockets. `ChatGateway` uses the same shared infrastructure for `/chat`.

The root `AppModule` imports `AuthModule`, `ChatModule`, and `WebSocketModule`, so the gateways are registered when the app starts. The manager tracks connections and sends messages; it does not create routes by itself. The `@WebSocketGateway` classes define the routes and their message handlers.

## Test

```bash
pytest
```

## Project structure

```text
src/booksapi/
|-- auth/
|   |-- auth_controller.py
|   |-- auth_service.py
|   |-- auth_websocket_guard.py
|   |-- auth_module.py
|   `-- gateways/
|       `-- auth_gateway.py
|-- chat/
|   |-- chat_service.py
|   |-- chat_module.py
|   `-- chat_gateway.py
|-- websocket/
|   |-- websocket_module.py
|   `-- websocket_manager.py
|-- users/
|-- database/
|-- config/
|-- app_module.py
`-- main.py
```

`AuthModule` and `ChatModule` register their gateways as providers and import `WebSocketModule`. `websocket/` re-exports PyNest's shared module and manager. PyNest's FastAPI integration handles the WebSocket transport, so booksapi does not need a separate adapter.

Feature modules register their own gateways as providers. `websocket/` re-exports PyNest's shared module and manager. PyNest's FastAPI integration handles the WebSocket transport, so booksapi does not define a separate adapter.
