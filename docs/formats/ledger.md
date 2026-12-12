# Ledger: sample data format 1

What Demo sends Ledger's `POST /_studio/accounts/{account}/demo/load` in `records`. The common
fields and conventions are in `README.md`.

Ledger is double-entry, so it doesn't write records straight into its database. It makes a new set
of books for the sample business and **builds them through its own API**, in date order, exactly as
if someone had typed everything in: every invoice approved, every payment recorded, the books
balancing and everything in the audit trail. That takes a while, which is why StudioHub allows demo
loads up to 10 minutes. On a reset (`replace`), every set of books in the account goes first.

Accounts are named, as in the country pack's chart (`Rent`, `Bank fees`, `Contractors`, …), plus
any in `accounts`. `bank` means the bank account. Contacts and items are referred to by key.
Amounts are money strings; documents use tax-inclusive amounts unless `amounts` says `exclusive`.


`staff` (as in every format: `{key, name, email}` for the staff who sign in) comes first. Ledger
builds the books through its own API as the first of them with a StudioHub ID in `people`: the
studio's manager. Without one it refuses the load.

## `organisation`

`{name, country, tax_registered, region, address, business_number, phone, email, payment_details,
payment_terms_days}`: what the setup questions and Settings > Organisation ask.

## `accounts`

Accounts to add to the chart: `{name, type, code, description}`, `type` being `income`, `expense`,
`asset`, `liability` or `equity`.

## `contacts`

`{key, name, kind, email, address}`, `kind` being `customer` or `supplier`. A customer's key is
Contact's key for the same person where there is one.

## `items`

`{key, code, name, kind, sale_price, sale_account, purchase_price, purchase_account}`, `kind` being
`service` or `product`.

## `opening`

`{switch_date, lines: [{account, debit | credit}]}`: the balances when the business started using
Ledger.

## `invoices` and `bills`

| Field | Type | Notes |
| --- | --- | --- |
| `key` | string | |
| `contact` | key | |
| `date` | date | |
| `due_date` | date | optional; else the payment terms |
| `reference` | string | optional |
| `lines` | list | `{description, quantity, unit_price, account, item, tax_code}`; `item` or `account` |
| `draft` | bool | optional: leave it as a draft |
| `payments` | list | `{date, amount}`; no `amount` pays what's left |

## `quotes`

Like invoices, plus `status` (`sent`, `accepted` or `declined`) and, for an accepted one,
`invoice: {date, due_date, payments}`: it's turned into an invoice then.

## `money`

Money in or out of the bank that isn't an invoice or bill: `{key, direction, date, account, amount,
description, contact, tax_code}`, `direction` being `in` or `out`.

## `journals`

`{key, date, memo, lines: [{account, debit | credit}]}`.

## `repeats`

`{document, name, start_date, action}`: a document key to repeat monthly from `start_date`;
`action` is `draft` or `approve`.

## `bank`

The bank statement: `{since, extra, rules}`. Ledger writes a statement of everything that went
through the bank from `since` (payments and money in and out), adds the `extra` lines
(`{date, description, amount}`, negative for money out) that aren't recorded yet, imports it,
matches what it can, then adds the `rules` (`{contains, direction, account, contact, description}`)
and lets them record what they cover.

## `layout` and `lock_through`

`layout: {name, starter}` is the invoice design to use; `lock_through` (a date) locks the books up
to then, as if that tax period's return had been filed.

## What Ledger answers

`ids` has every contact, item and document key; `counts` how many of each.
