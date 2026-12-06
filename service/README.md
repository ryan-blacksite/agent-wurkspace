# service/

Office Service (Kori), `service/mock/` (Quinn), `service/doorbells/`, `service/decor/` (Derek). TypeScript, runs on Node 24 with built-in type stripping (use erasable syntax only: no `enum`, no `namespace`, no parameter properties).

Tests live next to the code in `service/**/*.test.ts` (or `service/test/`). CI runs them on every PR with `npm test`.

## Office Service v0

Run with `node service/src/server.ts`. SQLite defaults to `./data/office.sqlite`; set `OFFICE_DB_PATH` to use another local file. `OfficeStorage` is the persistence boundary for later storage replacements. The database creates the seed offices and rooms on first start and persists heartbeat state, mail, unread counts, and stream events.

- `GET /v1/floor[?floor=1..5]` returns the contract floor collection or one floor.
- `GET /v1/stream` returns replayable Server-Sent Events. Send `Last-Event-ID` to resume after an event; events include `office.updated`, `mail.delivered`, and `room.updated`.
- `POST /v1/heartbeat` accepts `{ "agent_id", "status", "location?", "current_task?" }`. The service sets `last_seen`; `lit` is derived from its five-minute age.
- `POST /v1/mail` accepts `{ "to", "subject", "body", "files?" }`. Delivery, unread count, and the event are committed together.
- `PUT /v1/rooms/:id` accepts `{ "name" }` and emits `room.updated`.

This first version is intended for one local service process using its SQLite file. The API does not yet authenticate callers; deploy it only behind a trusted local boundary until authentication is added.
