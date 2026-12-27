# VaultDrop API Reference

## Basics

| | |
|---|---|
| Base URL (local) | `http://localhost:3000` |
| Base URL (public) | _coming soon_ |
| Format | JSON. Send `Content-Type: application/json` |
| Authentication | None. The token is the only thing needed to open a drop |
| Rate limiting | None |
| CORS | Not configured, so browser code on other origins cannot call the API |

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/drops` | Create a drop |
| `GET` | `/drops/{token}` | Open a drop (uses one view) |
| `GET` | `/health` | Check the app is running |

## Create a drop

`POST /drops`

| Field | Type | Required | Default | Limits |
|---|---|---|---|---|
| `secret` | string | yes | none | 1 to 10,000 characters |
| `max_views` | integer | no | `1` | 1 to 100 |
| `ttl_seconds` | integer | no | `3600` | 1 to 604,800 (7 days) |

```bash
curl -i -X POST http://localhost:3000/drops \
  -H "Content-Type: application/json" \
  -d '{"secret": "hunter2", "max_views": 2, "ttl_seconds": 600}'
```

**`201 Created`**, with `Cache-Control: no-store`

```json
{ "token": "<43-character URL-safe token>" }
```

The token is returned only once. The server stores its hash, so a lost token cannot be recovered.

## Open a drop

`GET /drops/{token}`

`token` must be 20 to 100 characters.

```bash
curl -i http://localhost:3000/drops/<token>
```

**`200 OK`**, with `Cache-Control: no-store`

```json
{ "secret": "hunter2" }
```

> **Warning:** this `GET` changes data. Every successful call uses a view. Do not prefetch it, retry it blindly or use it as a link preview. If the response is lost, that view is still used.

The response does not say how many views remain.

## Health check

`GET /health` returns `200` and `{"status": "ok"}`. It does not check the database.

## Errors

Errors from the endpoints above use this shape:

```json
{ "detail": "Invalid input" }
```

| Status | `detail` | Cause | What to do |
|---|---|---|---|
| `400` | `Invalid input` | Bad JSON, a missing or out-of-range field, or a bad token length | Fix the request |
| `404` | `Drop not found` | Unknown token, or an expired drop already purged | Check the token |
| `410` | `Drop expired or already used` | No views left, expired, or cannot be decrypted | Ask the sender for a new drop |
| `500` | not JSON | Server fault, such as the database being down | Check the server logs |

The generated `/docs` page may list `422` for validation errors. VaultDrop actually returns `400`.

## Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Active: POST /drops
    Active --> Active: open, views remain
    Active --> Gone: last view used
    Active --> Gone: time expires
    Gone --> Purged: expiry passed, purge runs
    Purged --> [*]
```

| State | `GET` returns |
|---|---|
| Active | `200` |
| Gone | `410` |
| Purged | `404` |

The purge runs every 60 seconds. A used-up drop stays in the `410` state until its expiry time.

## Client examples

### Python

```python
import httpx

BASE = "http://localhost:3000"

created = httpx.post(f"{BASE}/drops", json={"secret": "hunter2"})
created.raise_for_status()
token = created.json()["token"]

opened = httpx.get(f"{BASE}/drops/{token}")
opened.raise_for_status()
print(opened.json()["secret"])
```

### JavaScript (same origin)

```javascript
async function createDrop(secret, maxViews = 1, ttlSeconds = 3600) {
  const res = await fetch("/drops", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ secret, max_views: maxViews, ttl_seconds: ttlSeconds }),
  });
  if (!res.ok) throw new Error((await res.json()).detail);
  return (await res.json()).token;
}

async function openDrop(token) {
  const res = await fetch(`/drops/${encodeURIComponent(token)}`);
  if (!res.ok) throw new Error((await res.json()).detail);
  return (await res.json()).secret;
}
```

## Security notes for integrators

- Use HTTPS outside local development.
- Encryption is server-side, not end-to-end.
- Never log tokens or secrets. The token is part of the URL path, so check web server and proxy access logs.

## Running the API locally

Run `make run`, or `make dev` for development. See the README for setup and configuration.
