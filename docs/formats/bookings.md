# Bookings: sample data format 1

What Demo sends Bookings' `POST /_studio/accounts/{account}/demo/load` in `records`. The common
fields and conventions are in `README.md`.

| Record | Fields |
| --- | --- |
| `team` | `{key, name, email}`: team members. One whose key is in `people` is linked to that StudioHub person; the rest are team members who can be booked but don't sign in |
| `rooms` | `{key, name, capacity}` |
| `types` | `{key, name, slug, kind, owner, duration, capacity, description, colour, location}`: `kind` is `group` (classes) or `appointment`; `owner` a team key; `location` an address, or empty for the business's |
| `timetable` | `{key, type, by, room, weekday, start, starts_on}`: a weekly class, `weekday` 1 (Monday) to 7, `start` `HH:MM` in the business's time zone |
| `customers` | `{key, name, email, phone, notes, created_at}`: `key` is Contact's key for the same person |
| `sessions` | `{key, type, timetable, occurs_on, by, room, start, end, capacity, note, cover}`: one class on one date. `timetable` and `occurs_on` (a date) tie it to its timetable row, so Bookings won't make it again; `cover` true when `by` is covering for the usual person |
| `places` | `{key, session, customer, status, booked_at, cancelled_at, reason}`: `status` is `confirmed` (came, or is coming), `no_show` or `cancelled` |
| `appointments` | `{key, type, by, customer, start, end, status, booked_at}`: one-to-one bookings |

Bookings writes them straight into its database in one transaction. It doesn't email anyone about
them, though the usual reminders go out (to the mail sink) for places in the next day or so, as
they would for any booking. Waiting lists aren't in Bookings yet, so none are loaded.

## What Bookings answers

`ids` has every team member, room, type, timetable row, customer, session, place and appointment key;
`counts` how many of each.
