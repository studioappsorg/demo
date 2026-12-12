# Inbox: sample data format 1

What Demo sends Inbox's `POST /_studio/accounts/{account}/demo/load` in `records`. The common
fields and conventions are in `README.md`.

| Field | Type | Notes |
| --- | --- | --- |
| `domain` | string | the email domain, used when the account hasn't chosen one |
| `staff` | list | the staff who sign in, `{key, name, email}`; `people` maps them to StudioHub's user ids |
| `mailboxes` | list | below |
| `messages` | list | below |

## `mailboxes`

`{key, kind: "person"}` is a staff member's own mailbox (`key` is their staff key): Inbox makes it
at the account's domain, as it does for everyone the hub gives Inbox to.

`{key, kind: "shared", local, name, members}` is a shared mailbox at `local@` the domain. `members`
are staff keys, and `owners` for every owner the account has.

## `messages`

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `mailbox` | key | the mailbox it's in |
| `folder` | string | `inbox`, `sent`, `junk` or `archive` |
| `from`, `to`, `cc` | address, list of addresses | an address is `{name, email}`, or `{mailbox}` for one of the mailboxes above (Inbox fills in its address) |
| `subject` | string | |
| `at` | moment | when it arrived (or was sent) |
| `text` | string | the body, plain text |
| `message_id`, `in_reply_to`, `references` | strings | the headers that make a conversation |
| `seen`, `flagged`, `answered` | booleans | read, starred, replied to |

Inbox places each message straight into its folder on the mail server, as if it had arrived.
Nothing is sent.

## What Inbox does

An account counts as empty while it has no shared mailboxes and no mail in anyone's mailbox. With
`replace`, the shared mailboxes are removed and everyone's own mailbox is emptied first.

## What Inbox answers

`ids` maps each mailbox key to Inbox's id for it; `counts` the mailboxes and messages; `warnings`
mailboxes it couldn't fill (a staff member StudioHub hasn't given Inbox, or a shared mailbox nobody
can open).
