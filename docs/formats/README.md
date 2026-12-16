# Sample data formats

One file per app, `<slug>.md`, describing format 1 of that app's document: what Demo sends in
`records`, and what the app's loader writes. Both sides follow it; the app's loader test keeps a
copy of the document (`studio-demo build --app <slug>`), and Demo's tests check its exporter.

Every document has:

| Field | Meaning |
| --- | --- |
| `format` | `1` |
| `business` | Added by StudioHub: `name`, `time_zone`, `currency` |
| `people` | Added by StudioHub: scenario key → StudioHub user ID, for staff who sign in |
| `refs` | Added by StudioHub: `"<app>.<key>"` → the ID an earlier app gave that record |
| `replace` | Added by StudioHub: true on a reset (empty the account's data first) |
| `records` | The app's own records, below. Every record has a `key`, unique within the document |

Conventions in every format:

- **Moments** are ISO 8601 in UTC with a `Z` (`2026-12-01T22:15:00Z`); **dates** are `YYYY-MM-DD`
  in the business's time zone.
- **Money** is a string with two decimals (`"210.00"`), in `business.currency`, tax included unless
  a field says otherwise.
- **People** are referred to by key. A staff member's key is in `people` when they sign in;
  everyone else (members, customers) is a record in the app that keeps people, and other apps
  give the same key so the loaders can match them (Contact's `refs` carry the IDs).
- `records.staff`, where a format has it, lists the staff who sign in (`{key, name, email}`), so an
  app can know them before StudioHub's own update about them arrives.
- A loader answers `{"ids": {key: id}, "counts": {"<what>": n}, "warnings": []}`.

Apps with a format so far: Contact, Ledger, Members, Bookings, Forms, Campaign (`mail`), Pages, Groups, Inbox. The rest arrive with each app's loader (Demo-Design §12, D5–D12).
