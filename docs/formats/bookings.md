# Bookings: sample data format 1

What Demo sends Bookings' `POST /_studio/accounts/{account}/demo/load` in `records`. The common
fields and conventions are in `README.md`.

`business.staff`, `{one, many}`, says what the business calls its staff ("Instructor",
"Instructors"); Bookings 0.28.0 uses it for its staff page, buttons and emails. Swan River Yoga
sends Instructor and Instructors.

| Record | Fields |
| --- | --- |
| `team` | `{key, name, email, weekly_email}`: team members. One whose key is in `people` is linked to that StudioHub person; the rest are team members who can be booked but don't sign in. Each gets a calendar link; `weekly_email` true for those who get next week's classes on Sunday (Bookings 0.26.0) |
| `rooms` | `{key, name, capacity}` |
| `types` | `{key, name, slug, kind, owner, duration, capacity, description, colour, location}`: `kind` is `group` (classes) or `appointment`; `owner` a team key; `location` an address, or empty for the business's. `needs_credit` true when a place takes classes from a member's pack (`credit_cost` of them, normally 1), and `waitlist` whether a full class has a waiting list (Bookings 0.26.0, optional) |
| `timetable` | `{key, type, by, room, weekday, start, starts_on}`: a weekly class, `weekday` 1 (Monday) to 7, `start` `HH:MM` in the business's time zone |
| `customers` | `{key, name, email, phone, notes, created_at}`: `key` is Contact's key for the same person |
| `sessions` | `{key, type, timetable, occurs_on, by, room, start, end, capacity, note, cover}`: one class on one date. `timetable` and `occurs_on` (a date) tie it to its timetable row, so Bookings won't make it again; `cover` true when `by` is covering for the usual person |
| `places` | `{key, session, customer, status, booked_at, cancelled_at, reason, credit, credit_ref}`: `status` is `confirmed` (came, or is coming), `no_show` or `cancelled`. `credit` is what happened to the class the place took from a pack: `held` (coming), `used`, `returned`, `waived` (no pack needed), or empty; `credit_ref` names it the same way Members' `class_bookings` do (Bookings 0.26.0) |
| `waitlist` | `{key, session, customer, status, joined_at, via}`: someone waiting for a full class. `status` `waiting`, or `offered` for a place that came free, kept for them until a couple of hours from the load (Bookings 0.26.0) |
| `appointments` | `{key, type, by, customer, start, end, status, booked_at}`: one-to-one bookings |

Bookings writes them straight into its database in one transaction. It doesn't email anyone about
them, though the usual reminders go out (to the mail sink) for places in the next day or so, as
they would for any booking.

## What Bookings answers

`ids` has every team member, room, type, timetable row, customer, session, place and appointment key;
`counts` how many of each.
