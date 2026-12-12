# Forms: sample data format 1

What Demo sends Forms' `POST /_studio/accounts/{account}/demo/load` in `records`. The common
fields and conventions are in `README.md`.

`forms` is a list, each:

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `name` | string | the owner's name for it |
| `slug` | string | its address: `/f/<slug>` |
| `definition` | object | the form itself, as Forms stores it (title, intro, fields, submit label, success, theme). It's checked like a form saved in the app |
| `settings` | object | optional: notifications, auto-reply, spam, privacy, limits (Forms' own settings) |
| `published_at` | moment | when it went live; it's open |
| `views` | list | `{day, views}`: visits to the form by day |
| `submissions` | list | below |

A submission is `{key, answers, name, email, status, starred, created_at, notes}`: `answers` maps
each field's key to its answer (a string, a list for multiple choice, `true`/`false` for yes/no and
consent); `status` is `new`, `read`, `done` or `spam`; `notes` is a list of `{author, body, at}`.

Forms writes them straight into its database in one transaction. Nothing is emailed, and nothing is
passed on to Campaign, Ledger, webhooks or the hub: they happened in the past.

## What Forms answers

`ids` has every form and submission key; `counts` how many of each.
