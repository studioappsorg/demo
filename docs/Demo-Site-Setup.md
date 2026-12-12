# Setting up a demo site

How to put Swan River Yoga online for people to try: a StudioHub server with every Studio app
installed, the sample business loaded, email caught by the mail sink, and a reset every night.
About an hour, most of it waiting for installs.

You'll end up with:

| | |
|---|---|
| The demo | `https://demo.getstudioapps.com` (or whichever name you choose) |
| Its email | caught by the mail sink, readable at `https://sink.getstudioapps.com` |
| Logins to publish | Studio manager, Bookkeeper and Member (step 9) |
| Your login | the Owner, private, for looking after it |

## What you need

- **A server** for the demo: a fresh Ubuntu or Debian VPS. With every app and Inbox's mail server
  running, give it at least 4 GB of RAM.
- **DNS** for two names: the demo (`demo.getstudioapps.com`) and the sink
  (`sink.getstudioapps.com`). The sink can live on the same server.
- **These versions or later** (older apps are skipped by the demo, not broken by it):

  | App | Version |
  |---|---|
  | StudioHub | 0.10.1 |
  | Contact | 0.5.0 |
  | Ledger | 0.20.0 |
  | Members | 0.5.0 |
  | Bookings | 0.21.0 |
  | Forms | 0.17.0 |
  | Campaign | 0.17.0 |
  | Pages | 0.34.0 |
  | Inbox | 0.4.0 |
  | Demo | 0.1.0 |

## 1. Publish the catalog

The demo server installs apps from the catalog, so the catalog must name these versions first.

1. In GitHub, check that the **demo** package is public (Packages → demo → Package settings →
   Change visibility → Public). It's new, so it starts private, and servers pull images without
   signing in. Do the same for any other package still private.
2. The catalog itself is already published: `https://getstudioapps.com/catalog.json` redirects to
   `catalog/catalog.json` on studio_hub's main branch, which has every version above and the Demo
   entry. (If your site's `.htaccess` predates that redirect, upload the file instead.)

## 2. Set up the mail sink

Follow `sink/README.md` in the demo repository, "Setting it up (once)". In short:

1. Point `sink.getstudioapps.com` at the server with an **A record, not proxied** (SMTP doesn't pass
   through Cloudflare's proxy), and open port **587**.
2. Copy `sink/` to `/opt/studioapps/sink`, add its site to the shared Caddy
   (`studioapps site add sink --file Caddyfile.snippet`), and copy `.env.example` to `.env`.
3. Make `config/smtp-users` and `config/ui-users` (one `username:password` per line, different
   passwords), then `docker compose up -d`.
4. Open `https://sink.getstudioapps.com` and sign in with a `ui-users` line.

If the sink is on the demo server itself, do this after step 3 below (the shared Caddy comes with
StudioHub).

## 3. Install StudioHub

On the fresh server:

```sh
curl -fsSL https://getstudioapps.com/hub | sudo bash
```

It prints a one-time setup code. Point `demo.getstudioapps.com` at the server (an A record), then
open `http://<server IP>/` in a browser:

1. **Setup code:** paste it.
2. **Address:** `demo.getstudioapps.com`. The hub checks the DNS, gets its certificate and moves
   you to `https://`.
3. **Account:** this becomes the demo's account. Use a plain name such as `swanriver`; the
   business name doesn't matter (the demo sets it). Your owner login is yours alone: don't
   publish it.

## 4. Send the account's email to the sink

**Settings → Email:**

- Choose **Mail server**
- Server `sink.getstudioapps.com`, port `587`, security **STARTTLS**
- Username and password: a line from the sink's `config/smtp-users`
- From: `demo@swanriveryoga.example` (the sink can search by it, so you can tell demos apart)

Save. The test email it sends should appear on the sink's page. **Nothing loads until this is
done:** the demo checks that the account sends through exactly the sink's host, so a demo can never
email a real person.

## 5. Install the apps

**Apps → Check for new apps and versions**, then install, in any order: **Contact, Ledger,
Members, Bookings, Forms, Campaign, Pages, Inbox**. Wait for each to say it's running.

Inbox also asks the shared Caddy for `mail.`, `autoconfig.` and `autodiscover.` names under the
hub's parent domain (for `demo.getstudioapps.com`, that's `mail.getstudioapps.com` and so on).
The demo doesn't receive mail from outside, so don't point those names at the demo server; Caddy
simply won't get certificates for them.

Don't open them to set anything up: the demo needs them empty. (Opening one to look is fine.
Inbox is the exception: leave its domain unchosen, and the demo sets it to
`swanriveryoga.example`.)

Then install **Demo** and open it from the app switcher. Only the Owner can use it.

## 6. Load the sample business

Open **Demo**. Under **The sample business** it should show:

- **OK** · Email goes to the mail sink (sink.getstudioapps.com), so nothing is really sent.
- **8** · apps get sample data.

and under **Sample data**, **Yes** beside each app. "Not yet" means the app is older than the table
above (or Demo has no sample data for it): update it from Apps first.

Press **Load the sample business**, type the account's name to confirm, and press **Load it**. It
takes a few minutes (Ledger builds a year of books, Pages publishes the site, Inbox fills its
mailboxes). **What happened** then lists each app as `loaded` with its counts, `skipped` or
`failed` with the reason. The StudioHub bar now shows "Demo · resets daily at 2:00".

If an app failed, fix the reason, then press **Reset now**: it loads every app again from scratch.

## 7. Choose the nightly reset

Under **Nightly reset**, **Reset every night at** is ticked, at 2:00 in the business's time zone
(Perth). Every
night the sample business is loaded afresh, so today's timetable is always today and whatever
visitors changed is gone by morning. Pick a time when nobody's likely to be trying it.

## 8. Look it over

Sign in as each demo login (step 9) in a private window, and check:

- **Bookings:** today's classes, Sarah booked in tomorrow, next Wednesday's Yin covered by Hannah,
  Thursday's 6pm Power full.
- **Contact:** Coastline Engineering's deal won, Sarah's history.
- **Ledger** (as the Bookkeeper): a year of invoices and bills, a reconciled bank account.
- **Members** (as Sarah): her 10-class pack, Yoga Basics and the Pose Library.
- **Campaign:** six sent newsletters with their figures, one scheduled, one draft.
- **Pages:** the studio's website and blog, with six months of visits.
- **Inbox:** hello@ with Megan's workplace yoga thread; Priya's own mailbox.

Anything the demo sends (a newsletter going out, a booking confirmation, a reply in Inbox) lands
on the sink's page and nowhere else.

## 9. Publish the logins

The Demo screen lists them under **Demo logins**. As shipped:

| Who | Sign in at | Email | Password or code |
|---|---|---|---|
| Priya Nair, studio manager | StudioHub | `user@swanriveryoga.example` | `demo-studio-2026` |
| Jordan Ellis, bookkeeper (Ledger, read only) | StudioHub | `accounts@swanriveryoga.example` | `demo-studio-2026` |
| Sarah Whitfield, a member | Members' sign-in page | `member@swanriveryoga.example` | code `246810` |

Put these on the demo's page on getstudioapps.com. They're everyday roles: visitors can't change
email, domains, people or the account, and demo logins can't change their password, so one visitor
can't lock out the next. (The password and code come from the Demo entry's `DEMO_PASSWORD` and
`DEMO_MEMBER_CODE`.)

## Looking after it

- **Updates:** update apps from Apps as usual. A new app version that changes its sample data needs
  the matching Demo version; the next nightly reset picks both up.
- **Stop being a demo:** the button on the Demo screen removes the bar's notice and stops the
  nightly reset; the sample data and the demo logins stay until you remove them.
- **The first load's backup:** the hub kept a manual backup of the empty account before the first
  load (Settings → Backups). Delete it once you're happy.
- **Disk:** the sink keeps the newest 20,000 messages and deletes older ones, so it never fills up.

## If something goes wrong

| What you see | Why, and what to do |
|---|---|
| "Email for this account goes to … not the mail sink" | Step 4: the server must be exactly `sink.getstudioapps.com` (the Demo entry's `DEMO_SINK_HOST`) |
| "This account already has …" on the first load | That app has data: the demo only goes into an empty account. Use a new account, or remove the data |
| An app is `skipped` | It's older than the table above, or not installed. Update or install it, then **Reset now** |
| An app `failed` with a time-out | The hub waits 10 minutes per app. Check the server isn't short of memory (`free -h`), then **Reset now** |
| Inbox `failed`, or says it isn't empty | The account chose a domain in Inbox already; the demo uses it. If its mailboxes have mail, it isn't empty: remove that mail or use a new account |
| Visitors see yesterday's timetable | The nightly reset didn't run: check the Demo screen's runs, and that the Demo app is running |
