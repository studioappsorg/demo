# Campaign: sample data format 1

What Demo sends Campaign's `POST /_studio/accounts/{account}/demo/load` in `records`. Campaign's
slug is `mail`. The common fields and conventions are in `README.md`.

## `lists`

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `name` | string | unique |
| `description` | string | |
| `double_opt_in` | boolean | |

## `contacts`

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `email` | string | unique |
| `first_name`, `last_name` | string | |
| `tags` | list of strings | |
| `created_at` | moment | |
| `lists` | list | below |

Each of `lists` is `{list, status, consented_at, subscribed_at, unsubscribed_at, source,
unsubscribe_source, unsubscribe_campaign}`: `list` is a list's key; `status` is `pending` (never confirmed), `subscribed`
or `unsubscribed`; `source` says where the consent came from, and `unsubscribe_source` (only when
unsubscribed) how they left, and `unsubscribe_campaign` the key of the campaign they left from, if any (its
report counts them). Campaign keeps a consent record for each: consent, then confirm for a
double opt-in list, then unsubscribe.

## `suppressions`

`{email, reason, detail, created_at}`: `reason` is `bounce`, `complaint` or `manual`. The email is
one of the contacts'.

## `campaigns`

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `name`, `subject`, `preheader` | string | |
| `from_name`, `from_email`, `reply_to` | string | |
| `document` | object | the email itself: Campaign's document, schema 2 (brand and sections). It's checked like one saved in the editor |
| `status` | string | `draft`, `scheduled` or `sent` |
| `lists` | list of keys | who it goes to |
| `tags` | list of strings | only contacts with one of these tags (empty: everyone on the lists) |
| `created_at` | moment | |
| `scheduled_at` | moment or null | for `scheduled`, in the future |
| `sent_at` | moment or null | for `sent` |
| `recipients` | list of keys | `sent` only: the contacts it went to |
| `bounced` | list of keys | `sent` only: recipients whose address bounced |
| `complained` | list of keys | `sent` only: recipients who marked it as spam |

A sent campaign is stored as Campaign would have left it: the rendered email kept as its
snapshot, one sent job per recipient, and a delivery event for each (a bounce instead for
`bounced`; a delivery and a complaint for `complained`).

Campaign writes it all straight into its database in one transaction. Nothing is sent and nothing
is passed on: it happened in the past. A `scheduled` campaign does go out when its time comes, so
it reaches the demo's mail sink.

## What Campaign answers

`ids` has every list, contact and campaign key; `counts` how many of each and how many emails the
sent campaigns sent.
