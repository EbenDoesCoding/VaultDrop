# Contributing to VaultDrop

Thanks for helping. Bug reports, fixes, tests and documentation are all welcome.

## Before you start

- Search the existing issues first.
- For a new feature or a large change, open an issue and agree the approach before writing code.
- **Never open a public issue for a security vulnerability.** Email <CONTACT_EMAIL> instead.

## Reporting a bug

Include:

1. What you did (steps to reproduce)
2. What you expected
3. What happened, with any error output
4. Your operating system and how you ran the app (`make run` or `make dev`)

Remove secrets, tokens, share links and your `DROP_KEY` from anything you paste.

## Setup

You need Git, Docker with Compose, [uv](https://docs.astral.sh/uv/) and Make. On Windows, we suggest WSL.

Fork the project, then:

```bash
git clone <YOUR_FORK_URL> vaultdrop
cd vaultdrop
git remote add upstream <REPOSITORY_URL>
make install
make dev
```

The app runs at <http://localhost:3000>.

## Project layout

| Path | Contents |
|---|---|
| `src/main.py` | App startup, purge loop, error handling |
| `src/routes.py` | HTTP endpoints |
| `src/models.py` | Request and response validation |
| `src/service.py` | Creating, opening and purging drops |
| `src/crypto.py` | Encryption |
| `src/db.py` | Database connection and table |
| `frontend/` | Web pages, styles and scripts |

Keep HTTP concerns in `routes.py` and drop logic in `service.py`.

## Making a change

1. Update your `main`, then branch from it:

   ```bash
   git switch main
   git pull upstream main
   git switch -c fix/short-description
   ```

   Use `fix/`, `feat/`, `docs/` or `test/` as the prefix.

2. Make one focused change.
3. Add or update tests. A bug fix needs a test that fails without the fix.
4. Run the checks:

   ```bash
   make fmt
   make lint
   make test
   ```

5. Commit with a short message in the imperative, such as `Fix expiry check on open`.
6. Push and open a merge request into `main`.

`make test` uses a separate, temporary database, so your development data is not touched. If port 55433 is taken, run `make test TEST_DATABASE_PORT=55500`.

## Merge request checklist

- [ ] Explains what changed and why, and links the issue
- [ ] `make lint` and `make test` pass
- [ ] Any CI pipeline on the merge request passes
- [ ] Docs are updated if behaviour or the API changed
- [ ] No secrets or `.env` file committed

A maintainer reviews every merge request before it is merged.

## Rules for security-sensitive code

- Never log secrets, tokens or keys.
- Never store a secret or raw token unencrypted or unhashed.
- Keep view counting safe under simultaneous requests.
- Use `secrets`, not `random`, for tokens.
- Use parameterised SQL queries only.

## Conduct

Be respectful, critique code rather than people, and assume good intent.
