# Members: sample data format 1

What Demo sends Members' `POST /_studio/accounts/{account}/demo/load` in `records`. The common
fields and conventions are in `README.md`. Money here is cents (Members' own unit) as an integer,
in the business's currency.

| Record | Fields |
| --- | --- |
| `members` | `{key, name, email, timezone, notes, created_at, last_seen_at}`. `key` is Contact's key for the same person |
| `business_types` | What the business sells, in order: `classes`, `digital`, `courses`, `community` (Members 0.6.0; older Members ignores it) |
| `products` | `{key, name, slug, type, template, summary, description, price}`: `type` is `membership`, `digital` or `bundle`; `template` the product template it fits (`class_pack`, `unlimited`, `intro_offer`… in Members 0.6.0, optional); `credits` how many classes each purchase gives, or `credits_unlimited: true`, with `credit_kind` (normally `class`; Members 0.7.0, optional); `price` is `{kind, label, amount, access_days}` (`kind` `one_off` or `free`; `access_days` how long a purchase lasts, null for good) |
| `collections` | `{key, title, summary, unlocked_by, items}`: `unlocked_by` lists product keys whose active purchases open it; each item `{key, title, body, preview, files}`, `body` Markdown, each file `{key, title, filename, markdown}` |
| `orders` | `{key, member, product, amount, paid_at, ends_at, renewal}`: a paid purchase and the access it gave, from `paid_at` to `ends_at` |
| `downloads` | `{member, file, at}`: who downloaded what, when |
| `signin_code` | A 6-digit code the sample members can sign in with, instead of an emailed one (the email would go to the mail sink) |

Members writes each file as a PDF made from its Markdown. The access rule is Members' own: an
order's access opens the collections its product unlocks until `ends_at`, and a renewal opens
them again.

## What Members answers

`ids` has every member, product, collection, item, file and order key; `counts` how many of each.
