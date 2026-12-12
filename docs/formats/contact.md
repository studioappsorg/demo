# Contact: sample data format 1

What Demo sends Contact's `POST /_studio/accounts/{account}/demo/load` in `records`. The common
fields (`format`, `business`, `people`, `refs`, `replace`) and conventions are in `README.md`.

Contact loads first, so every other app can point at its people through `refs`
(`"contact.<key>"` → Contact's person ID).

## `staff`

The staff who sign in, so Contact can know them before StudioHub's own update reaches it:
`{key, name, email}`. Their StudioHub IDs are in `people`.

## `organisations`

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `name` | string | |
| `website`, `email`, `phone` | string | optional |
| `tags` | list of strings | optional |
| `notes` | string | optional |
| `created_at` | moment | |

## `people`

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | The scenario's key (`sarah`, `member-012`); other apps use the same key |
| `first_name`, `last_name` | string | |
| `job_title` | string | optional |
| `email` | string | lower case; their only email |
| `phone` | string | optional; mobile |
| `organisation` | key | optional: an `organisations` key |
| `role` | string | optional: their role at the organisation |
| `stage` | `lead`, `prospect`, `client`, `past` or `""` | lifecycle stage |
| `tags` | list of strings | |
| `source` | string | how they found the business: `website`, `walk-in`, `referral`, `instagram`, `workplace` |
| `marketing` | `granted`, `withdrawn` or `unknown` | marketing consent |
| `do_not_email` | bool | optional |
| `notes` | string | optional |
| `owner` | staff key | optional: who looks after them (a key in `people`, if they sign in) |
| `created_at` | moment | |

## `activities`

The timeline. `type` is `note`, `call`, `meeting`, `email` (a one-to-one email) or `external`
(something that happened in another app).

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `type` | string | as above |
| `person` | key | optional |
| `organisation` | key | optional |
| `deal` | key | optional: a `deals` key |
| `subject` | string | |
| `body` | string | optional |
| `occurred_at` | moment | |
| `direction` | `in` or `out` | emails and calls |
| `by` | string | the staff member's name |
| `by_key` | staff key | optional, when they sign in |
| `app` | string | `external` only: the app it happened in (`members`, `bookings`, `forms`, `ledger`) |

## `deals`

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `title` | string | |
| `person`, `organisation` | key | optional |
| `value` | money | |
| `stage` | `qualified`, `proposal`, `negotiation`, `won` or `lost` | |
| `expected_close` | date | optional |
| `lost_reason` | string | `lost` only: `Price`, `Timing`, `Went with someone else`, `Stopped replying`, `Not a good fit` |
| `notes` | string | optional |
| `owner` | staff key | optional |
| `created_at` | moment | |
| `closed_at` | moment | won or lost only |

## `tasks`

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `title` | string | |
| `notes` | string | optional |
| `due_date` | date | optional |
| `due_time` | `HH:MM` | optional |
| `priority` | `low`, `normal`, `high` | |
| `person`, `organisation`, `deal` | key | optional |
| `assignee` | staff key | optional |
| `created_at` | moment | |
| `completed_at` | moment | set when it's done |

## `sequences`

Personal follow-ups. Each step waits `delay_days` after the previous one.

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `name`, `description` | string | |
| `steps` | list | each `{type: "email" or "task", delay_days, send_mode: "review" or "auto", subject, body, task_title}` |
| `enrolments` | list | each below |
| `created_at` | moment | |

An enrolment is `{key, person, sender, status, started_at, finished_at, stop_reason, steps}`, where
`sender` is a staff key, `status` is `active`, `completed` or `stopped`, and `steps` has one entry
per sequence step that has been reached: `{status, scheduled_at, completed_at, draft_subject,
draft_body}`, `status` being `scheduled`, `due` (waiting for review), `sent`, `done` or `cancelled`.

## What Contact answers

`ids` has every person, organisation, deal, task and sequence key; `counts` has how many of each.
