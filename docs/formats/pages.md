# Pages: sample data format 1

What Demo sends Pages' `POST /_studio/accounts/{account}/demo/load` in `records`. The common
fields and conventions are in `README.md`.

## `staff`

The staff who sign in (`{key, name, email}`), as in every format. `people` in the request maps
their keys to StudioHub's user ids.

## `site`

| Field | Type | Notes |
| --- | --- | --- |
| `template` | object | the whole site as a Pages template document, `"format": "studiosite/1"`: theme, globals (name, menu), pages with their sections, and collections with their items (the blog). Pages checks it exactly as it checks an uploaded template |
| `assets_from` | string | the id of an installed template whose screenshot and `assets/` (fonts) the site uses, e.g. `org.studioapps.templates.service-business` (Studio Ink) |
| `members` | list | `{person, role}`: a staff key and their role on the site, `manager`, `editor` or `author` |
| `publish` | boolean | publish it once it's made |

Sections that embed a form from Forms use `studio/form` with `{"form": {"slug", "title"}}`: the
site finds Forms by its address, so no ids are needed. Links to Members' packs are its public pack
pages, `/members/my/p/<slug>`.

## `visits`

| Field | Type | Notes |
| --- | --- | --- |
| `days` | list | `{day, views, visitors, pages}`: one per day, `pages` mapping each address to its views |
| `visits` | list | the detailed visits (the last 30 days): `{visitor, started_at, ip, country_code, country, region, city, browser, os, device, referrer, views}`; `views` is a list of `{path, title, at, seconds}` |

`visitor` is a key: visits with the same key are the same person coming back. Addresses come from
the documentation ranges only (`192.0.2.x`, `198.51.100.x`, `203.0.113.x`).

## What Pages does

An account counts as empty while it has no sites but Pages' own sample, untouched; that sample is
removed. The site is made from the checked template, the members get their roles, the visits go in
and detailed visits are switched on, then it's published. If anything fails, nothing is left
behind.

## What Pages answers

`ids` has `site`; `counts` the pages, posts, visits, members given a role, and pages published;
`warnings` anything the template check left out.
