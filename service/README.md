# service/

Office Service (Kori), `service/mock/` (Quinn), `service/doorbells/`, `service/decor/` (Derek). TypeScript, runs on Node 24 with built-in type stripping (use erasable syntax only: no `enum`, no `namespace`, no parameter properties).

Start the service with `node service/start.ts`.
Set `PORT` to change the listening port (default `3000`).
Set `OFFICE_DB` to change the SQLite file; defaults to `%LOCALAPPDATA%\AgentWurkspace\office.db` on Windows and `./office.db` elsewhere.

Tests live next to the code in `service/**/*.test.ts` (or `service/test/`). CI runs them on every PR with `npm test`.

## Office Service v0

Run with `node service/src/server.ts`. SQLite defaults to `./data/office.sqlite`; set `OFFICE_DB_PATH` to use another local file. `OfficeStorage` is the persistence boundary for later storage replacements. The database creates the seed offices and rooms on first start and persists mail and unread counts.

- `GET /v1/floor[?floor=1..5]` returns the contract floor collection or one floor.
- `POST /v1/mail` accepts `{ "to", "subject", "body", "files?" }`. Delivery and unread count are committed together.

Heartbeat updates, the live stream and room updates are not included in this initial slice. This version is intended for one local service process using its SQLite file. The API does not yet authenticate callers; deploy it only behind a trusted local boundary until authentication is added.
