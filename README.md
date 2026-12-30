# VaultDrop

Vault Drop is an open source secret sharing application. You can share passwords, tokens and keys through links that self-destruct.

**Website:** _coming soon_

## What is it?

Secrets pasted into chat or email stay there for years. VaultDrop stores the secret encrypted and gives you a token and link instead. After the allowed number of views, or once time runs out, the secret can no longer be opened.

A **drop** is one stored secret plus its view limit and expiry time.

## Features

- One-time links by default, or up to 100 views
- Expiry from 1 second to 7 days (default: 1 hour)
- Secrets of up to 10,000 characters
- Encryption at rest
- Automatic clean-up of expired drops
- Web page and JSON API

## How it works

```mermaid
sequenceDiagram
    participant S as Sender
    participant V as VaultDrop
    participant D as PostgreSQL
    participant R as Recipient
    S->>V: Secret, view limit, lifetime
    V->>D: Token hash + encrypted secret
    V-->>S: Token
    S->>R: Share link
    R->>V: Open the drop
    V->>D: Lock row, check limits, use one view
    V-->>R: Secret
    Note over D: Last view erases the stored secret
```

1. The server creates a random token and stores only its SHA-256 hash.
2. The secret is encrypted with Fernet (symmetric, authenticated encryption).
3. Each successful open uses one view. A database row lock stops simultaneous requests from exceeding the limit.
4. A background job deletes expired rows every 60 seconds.

## Security model

Please read this before trusting VaultDrop with anything important.

- Encryption is **server-side, not end-to-end**. Whoever runs the server can read secrets.
- Anyone who has the link can open the drop.
- Run it behind **HTTPS**. The app itself serves plain HTTP.
- There is no rate limiting or user authentication. **yet**
- Erasing a secret clears it from the live row. Copies may persist in database logs, disk blocks or backups.
- Changing `DROP_KEY` makes existing drops unreadable, and opening one then erases it.
- The default database password in `compose.yaml` is for local development only.

## Tech stack

Python 3.12+, FastAPI, PostgreSQL 16, HTML/CSS/JavaScript, Docker Compose, uv, Make, pytest and Ruff.

## Getting started

You need Git, Docker with Compose, [uv](https://docs.astral.sh/uv/) and Make. On Windows, we suggest WSL.

```bash
git clone <https://github.com/EbenDoesCoding/VaultDrop.git> vaultdrop
cd vaultdrop
make help # lists available commands in the Makefile
make install
make run
```

Then open <http://localhost:3000>. The first run creates a `.env` file containing a new encryption key. Never commit that file.

| Command | What it does |
|---|---|
| `make install` | Installs dependencies |
| `make run` | Runs the app and database in Docker |
| `make dev` | Runs the database in Docker and the app locally |
| `make test` | Runs tests against a throwaway database |
| `make lint` | Checks code style and formatting |
| `make fmt` | Fixes style and formatting |
| `make down` | Stops the containers |

## Configuration

| Variable | Purpose |
|---|---|
| `DROP_KEY` | Fernet encryption key (required) |
| `DATABASE_URL` | PostgreSQL connection string |
| `PORT` | Local port for `make dev` (default 3000) |
| `TEST_DATABASE_PORT` | Test database port (default 55433) |

## API

### Create a drop

```bash
curl -X POST http://localhost:3000/drops \
  -H "Content-Type: application/json" \
  -d '{"secret": "hunter2", "max_views": 1, "ttl_seconds": 3600}'
```

If everything is set up, it returns `201` with `{"token": "..."}`.

### Open a drop

```bash
curl http://localhost:3000/drops/<token>
```

Returns `200` with `{"secret": "hunter2"}`. This uses up one view.

| Status | Meaning |
|---|---|
| `400` | Invalid input |
| `404` | Unknown token, or an expired drop already purged |
| `410` | Drop expired or already used |

`GET /health` returns `{"status": "ok"}`. API docs are at `/docs`.

## Contributing

Bug reports and fixes are welcome as long as all rules in CONTRIBUTING.md & Code of Conduct are followed.

1. Check the existing issues, or open one describing the problem.
2. **Fork** the project (your own copy on the server), then clone your fork.
3. Create a branch: `git switch -c fix/short-description`
4. Make your change and add a test for it.
5. Run `make fmt`, `make lint` and `make test`.
6. Commit, push, and open a merge request into `main`.

```bash
git clone <https://github.com/EbenDoesCoding/VaultDrop.git> vaultdrop
cd vaultdrop
git switch -c "fix/short-description"
# edit, then:
git add -A
git commit -m "Fix: short description"
git push -u origin fix/short-description
```

## Reporting security issues

Please **do not** open a public issue for a vulnerability. Email <ejohnvalson@gmail.com> instead.

## Contact

- **Maintainer:** Eben ([@BenDoesCoding](https://github.com/BenDoesCoding) on GitHub)
- **Email:** <ejohnvalson@gmail.com>
- **Bugs and ideas:** open an issue on the repository

## Contributors

VaultDrop began as a DCU group project.

- Special thanks for all my contributors that began this project and making it a reality.

## Licence

MIT License, we do not take responsibilty for any harm or misuse of this project.
