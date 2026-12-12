# Studio Apps Demo — Design

**Status:** v4 (lean Demo module, yoga studio); D1 built · **Date:** 12 Dec 2026 · **New repo:** `studioappsorg/demo`

## 1. Goal

A **Demo module** in the StudioHub catalog. Installing it on a fresh account and pressing **Load sample business** fills every app with a realistic, connected sample business. Anyone given the demo logins can sign in and click around. It works on any installation (your own demo server, a customer's trial, a hosted account) and is run entirely from the browser.

The demo must:

- show each app at its best, with enough data to look lived-in but not cluttered
- show the apps **working together**: the same people and transactions appear across apps
- always look current: today's classes are today, upcoming bookings stay upcoming, expiring packs stay about to expire
- be safe: no real email delivered (everything goes to a hosted mail sink), no real payments, and visitors can't change settings that matter
- reset itself every night, and rebuild identically every time

### Out of scope

- AstrologyStudio (not a StudioHub app)
- Tools (private)
- Performance or load testing data

---
## 2. The business

**Swan River Yoga** (fictional), a yoga studio in Perth, WA.

| Item | Value |
|---|---|
| Business | Daily timetabled yoga classes, class packs, digital downloads, corporate sessions |
| Location | Perth, WA (AU GST, AWST time zone) |
| Domain | `swanriveryoga.example` (reserved `.example` TLD, never resolves) |
| Demo address | `demo.getstudioapps.com` (hub), apps at `/contact`, `/ledger`, etc. |
| Brand | Calm sage accent, Studio Ink variant in Pages |
| Rooms | Main studio (capacity 20), small studio (capacity 10) |

### How the business works

- **Classes run every day at set times.** Each class on the timetable has its own instructor.
- **Class packs are the memberships.** A member buys a pack of classes and uses one credit per class booked. Packs expire; buying a new pack is a renewal.
- **Digital downloads** cover the basics of yoga and each pose. They unlock when someone buys a pack, and unlock again when they renew.

### Staff (StudioHub users)

| Person | Role | Demo login | Teaches |
|---|---|---|---|
| Alex Morgan | `user` (owns the studio in the story; the hub's Owner is you) | — | Also an instructor: 7 classes/week |
| Priya Nair | User | `user@swanriveryoga.example` | Studio manager, front desk; 3 classes/week |
| Jordan Ellis | Ledger accountant role | `accounts@swanriveryoga.example` | External bookkeeper; doesn't teach |

### Instructors (Bookings team members)

Instructors teach very different amounts, so the timetable and the instructor views look realistic.

| Instructor | Style | Classes/week | StudioHub login |
|---|---|---|---|
| Alex Morgan | Vinyasa, Power | 7 | User |
| Tom Becker | Vinyasa, Hatha | 6 | User |
| Mei Tanaka | Yin, Restorative | 5 | User |
| Priya Nair | Gentle Hatha | 3 | User |
| Sam Okafor | Power | 2 | User |
| Lena Fischer | Pregnancy yoga | 1 | User |
| Rafael Costa | Sunday Yin | 1 | User |
| Hannah Lee | Relief instructor | 0 regular, covers absences | User |

Plus a **member** login for the front end: `member@swanriveryoga.example` (Sarah Whitfield, see journeys).

All demo passwords are the same (e.g. `demo1234`). Demo people can't change their password or email, so published logins keep working. The Owner login is yours and stays private (§7.4).

### Weekly timetable (25 classes)

| Time | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| 6:00 am | Vinyasa · Alex | Power · Sam | Vinyasa · Alex | Power · Sam | Vinyasa · Alex | | |
| 7:30 am | | | | | | Vinyasa · Tom | |
| 8:00 am | | | | | | | Hatha · Tom |
| 9:30 am | Gentle Hatha · Priya | Hatha · Tom | Gentle Hatha · Priya | Hatha · Tom | Gentle Hatha · Priya | Pregnancy · Lena | |
| 12:15 pm | Vinyasa · Tom | Vinyasa · Alex | Vinyasa · Tom | Vinyasa · Alex | | | |
| 4:30 pm | | | | | | | Yin · Rafael |
| 6:00 pm | Yin · Mei | Power · Alex | Yin · Mei | Power · Alex | Restorative · Mei | | |
| 7:15 pm | Restorative · Mei | | | Restorative · Mei | | | |

Totals match the instructor table: Alex 7, Tom 6, Mei 5, Priya 3, Sam 2, Lena 1, Rafael 1 = 25. Main studio for everything except Pregnancy and Restorative (small studio).

---

## 3. Class packs and downloads

### Packs (sold in Members)

| Pack | Classes | Valid for | Price (incl. GST) |
|---|---|---|---|
| Intro pack (new students, once only) | 3 | 3 weeks | $39 |
| 5-class pack | 5 | 2 months | $115 |
| 10-class pack | 10 | 4 months | $210 |
| 20-class pack | 20 | 6 months | $380 |
| Unlimited month | Unlimited | 30 days | $169 |

- One credit is used per booked class; credits come back if the member cancels more than 12 hours before class.
- A late cancel or no-show uses the credit.
- Buying a new pack while one is active is a **renewal**: unused credits carry over until the old pack's expiry.

### Downloads (in Members)

| Download | Contents | Format |
|---|---|---|
| Yoga Basics | Breathing, alignment principles, props, class etiquette, how to start | PDF (~20 pages) |
| Pose Library | One page per pose: Sanskrit and English name, how to do it, benefits, cautions, modifications | 36 PDFs, grouped Standing / Seated / Balancing / Backbends / Inversions / Restorative |
| Pose Library (complete) | All 36 poses in one book | PDF |

**Unlock rule (as specified):** downloads open when a member buys a pack, and again when they renew.
Proposed behaviour for the demo: a download stays available while the member has an active pack. When the pack expires, the library shows the downloads as locked with a "Renew to unlock" button. See open question 1.

---

## 4. Cross-app customer journeys

These are what make the demo convincing. Each journey is a single scripted storyline with relative dates; the Demo module turns it into records for each app (§8).

### J1. Sarah: website → regular member (the headline journey)

| Day | App | Event |
|---|---|---|
| −75 | Pages | Reads the blog post "What to expect at your first yoga class" |
| −75 | Forms | Submits the new student form (experience level, any injuries) |
| −75 | Contact | Contact created from form; source = website |
| −75 | Campaign | Subscribed to Newsletter; enrolled in the 5-day "New to yoga" Series |
| −74 | Members | Buys the Intro pack (Stripe test); downloads unlock |
| −74 | Ledger | Tax invoice recorded from Members webhook |
| −73 to −56 | Bookings | Books and attends 3 classes (Gentle Hatha with Priya, Vinyasa with Tom, Yin with Mei); credits used |
| −55 | Members | Buys a 10-class pack; downloads open again |
| −55 | Ledger | Tax invoice recorded |
| −55 to −3 | Bookings | 8 classes attended, 1 late cancel (credit used) |
| −30 | Groups | Joins the private "Members' Circle" group; posts about her first headstand |
| +1 | Bookings | Booked into tomorrow's 6:00 am Vinyasa with Alex; **1 credit left** |
| +1 | Campaign | "Your pack is nearly used up" email recorded against Sarah in Contact |

This is the `member@` demo login: the member sees their booking, 1 credit remaining, and the unlocked downloads.

### J2. Lapsed member → renewal

| Day | App | Event |
|---|---|---|
| −150 | Members | Buys a 10-class pack |
| −30 | Members | Pack expires with 2 credits unused; downloads lock |
| −28 | Contact | Personal follow-up sequence starts ("We miss you") |
| −14 | Contact | Step 2 sent after review |
| −10 | Members | Buys a 20-class pack (renewal); downloads open again |
| −10 | Ledger | Tax invoice recorded |
| −9 onward | Bookings | Back attending twice a week |

### J3. Expired member, still lapsed

Pack expired 12 days ago; downloads locked; step 2 of their follow-up sequence waiting in "Review first" in Contact.

### J4. Corporate yoga: quote → deal → invoice

| Day | App | Event |
|---|---|---|
| −40 | Forms | Multi-step "Workplace yoga" request from Coastline Engineering (fictional) |
| −40 | Ledger | Task created from the request |
| −39 | Contact | Company and contact created; deal opened at "Enquiry" |
| −38 | Ledger | Quote for 8 weekly lunchtime sessions |
| −35 | Inbox | Email thread with their HR contact agreeing a start date |
| −30 | Contact | Deal moved to "Won" |
| −30 | Ledger | Quote converted to invoice; 50% deposit paid |
| −21 to +28 | Bookings | Weekly on-site session (Tom), half done |

### J5. Instructor cover

Mei is away next Wednesday. Her 6:00 pm Yin class shows Hannah Lee as cover. The 14 booked members were told about the change of instructor (recorded against each booking).

### J6. Full class and waitlist

Thursday's 6:00 pm Power class is full (20/20) with 3 on the waitlist. A cancellation at −1 day moved the first waitlisted member in.

---

## 5. Data per app

Volumes are targets. Enough to fill lists, charts and paging, without clutter.

### StudioHub
- Users and roles above; Appearance set (light, sage accent, buttons right)
- Business settings: name, address, ABN (a dummy one that fails the checksum)
- Home dashboard: today's classes and attendance, pack sales this month, visits, new contacts
- Audit log: ~2 weeks of realistic entries (generated by the seed run itself where possible)

### Bookings
- 8 team members (instructors) with their styles and photos (licensed or illustrated)
- 2 rooms with capacities
- Recurring timetable: the 25 weekly classes above
- 3 months of past classes with attendance, no-shows and late cancels
- Next 4 weeks: early-morning and evening classes 70–100% full, midday 40–60%
- Waitlists on popular classes; one cover instructor (J5)
- Corporate on-site sessions (J4)
- Private sessions: Alex offers 1:1 sessions, a few booked

### Members
- Products: the 5 class packs and 3 downloads above
- ~140 members: ~90 with an active pack, ~50 lapsed
- Credit balances spread out: some full, some nearly used, some about to expire
- Renewals history so the "renewed" count and chart look real
- Member dashboard: active pack, credits left, expiry, upcoming bookings, downloads, link to the Members' Circle group

### Contact
- ~220 people (members, enquiries, newsletter-only, corporate), ~10 companies
- Tags: `member`, `lapsed`, `intro`, `corporate`, `newsletter`, `instructor`
- Deals pipeline: ~8 corporate deals across all stages
- Notes and activity timeline on journey contacts
- Personal follow-up sequences: "We miss you" (lapsed members), "After your intro pack"
- Do-not-send flags on 3 contacts, 1 unsubscribe

### Campaign
- Lists: Newsletter (~180), Active members (~90), Lapsed members (~50), Corporate (~10)
- 6 sent campaigns over 6 months (new timetable, workshop announcement, winter challenge) with open/click stats; 1 draft; 1 scheduled for +3 days
- Series: "New to yoga" 5-day series, J1-style contacts at different steps
- Notifications templates: booking confirmation, class reminder, cancellation, waitlist place, change of instructor, pack purchased, pack nearly used up, pack expiring, downloads unlocked, invoice, password reset

### Ledger
- **AU entity**, GST registered, AU country pack
  - 12 months of history: ~600 sales invoices (pack sales from Members), ~10 corporate invoices, ~8 quotes, ~70 bills (rent, instructor invoices, mats, props, software)
  - Instructors paid as contractors: monthly bills per instructor, matching the classes they taught
  - Unearned income note: pack sales are income when sold (keeps the demo simple; see open question 4)
  - Stock: mats, blocks, straps, water bottles sold at the front desk; two items below reorder level
  - Bank transactions: mostly reconciled, ~10 waiting
  - Overdue: the corporate client's second instalment, 14 days overdue
  - Tasks: J4 request plus 2 others
  - Document templates customised (logo, "Tax Invoice" heading)

### Forms
- New student form (experience, goals, injuries or conditions to tell the instructor about, consent tick box)
- Workplace yoga request (multi-step, file upload for room photo)
- Newsletter signup (feeds Campaign)
- After-class feedback survey (rating per instructor)
- ~300 submissions over 6 months

### Pages
- Full site: Home, Timetable, Pricing (class packs), Instructors, Workplace Yoga, About, Contact, Blog
- Timetable page pulled from Bookings; Pricing page linking to Members checkout
- Instructor profiles with their weekly classes
- 8 blog posts in 3 categories (Beginners, Practice, Studio news), paginated
- Embedded forms (Forms)
- Visitor stats: 6 months of visits; IPs from documentation ranges only (192.0.2.x, 198.51.100.x, 203.0.113.x)

### Groups (when the Groups app exists)
- Public "Studio News" group: timetable changes, workshops, ~25 posts, readable without login
- Private "Members' Circle": ~30 posts and comments, members with an active pack only
- One revoked member, showing "Deleted account" on old posts

The Demo module skips any app that isn't installed, so Groups joins the demo when it ships.

### Inbox
- Mailboxes for Alex, Priya, Tom, Mei (firstname@)
- ~20 threads per mailbox: members asking about classes, instructors swapping shifts, prop supplier orders, J4 negotiation
- Mail the demo "sends" is caught by the mail sink (§9), not delivered to these mailboxes

---

## 6. App gaps this scenario exposes

Bookings 0.19–0.20 already covers most of what a yoga studio needs: group classes with places, rooms, a weekly timetable with who runs each class, cover for one session, waiting lists, cancel times and the public class timetable. What's left:

| Gap | App | Why the demo needs it |
|---|---|---|
| **Class credits**: Members sells packs, Bookings spends one credit per place | Members ↔ Bookings | Core of how the studio sells: balance, use, refund on early cancel, used on late cancel |
| **Downloads opened by an active pack** | Members | Check whether a time-limited membership can already open the downloads; if so, no work |
| **Instructor classes-taught report** | Bookings → Ledger | Paying instructors as contractors |
| **Timetable section** for Pages | Pages ↔ Bookings | Public timetable on the website (or embed Bookings' existing class timetable code) |

Until credits exist, the demo shows packs and credit balances in Members and the bookings in Bookings, without the two being linked. Payments stay where already decided: Members takes payment for packs, Ledger keeps the books, Bookings keeps no payments.

---

## 7. How it works

### 7.1 The pieces

```
StudioHub catalog
   └── Demo module (studioappsorg/demo)        holds the sample business, its screen, the nightly timer
          │  asks the hub (its app credential)
          ▼
StudioHub                                     demo people (no invites), its own parts, empty baseline,
   │                                           passes each app its part, nightly reset, banner
   │  signed /_studio calls (as today)
   ▼
Each app: POST /_studio/accounts/{a}/demo/load writes its part of the business, with its own dates

Hosted mail sink (sink.getstudioapps.com)     Mailpit: accepts mail, never delivers, web page to read it
```

No new lock system: visitors sign in with everyday roles, and the apps' existing rule (critical settings are Owner-only and shown disabled to everyone else) keeps them away from email, domains, people and installs.

### 7.2 Fresh accounts only

Demo runs only on an account where every installed app is still empty: a new install, or a new hosted account. The Demo screen checks this first and says which app has data if one does. There is no "turn off and put it back": a demo account is thrown away when it's no longer needed (delete the hosted account, or rebuild the demo server).

### 7.3 Setting up a demo

1. Install StudioHub and the apps as usual; the Owner login is yours and stays private.
2. In **Settings > Email**, choose Mail server and enter the sink's address and login (§9). This is the existing screen; nothing new.
3. Install **Demo** from Apps and open it.
4. The Demo screen shows the sample business, the reset time, which apps it will fill (and which it will skip because they aren't installed or have no loader), and **Load sample business**.
5. The Demo module calls the hub: `POST /_hub/api/apps/demo/accounts/{a}/demo/load` with the scenario's people, the hub's own parts, and one document per app.
6. The hub, in one job:
   1. checks every installed app is empty for the account
   2. backs up the account as it is (a manual backup, kept until deleted)
   3. creates the demo people with the scenario's password and grants, **without** sending invites, and marks them as demo people
   4. fills its own parts: business settings (never Sending) and the demo people
   5. calls each app's `/_studio/accounts/{a}/demo/load` in order (§8.4), passing on the IDs earlier apps made
   6. records the result: each app loaded, skipped or failed, with the reason; shown on the Demo screen
7. The hub marks the account as a demo account, which turns on the banner in `bar.js`: "Demo — resets daily at 2:00".

### 7.4 Demo logins

| Login | Role | What they see |
|---|---|---|
| Your own login | Owner | Kept private: your way in to change things |
| `user@swanriveryoga.example` | `user` in every app | Everyday use; settings visible but disabled |
| `accounts@swanriveryoga.example` | Ledger's accountant role | The bookkeeper's view |
| `member@swanriveryoga.example` | Member (front end) | Sarah's member area and bookings |

Demo people can't change their own password or email (the hub refuses it for people marked as demo people), so the published logins keep working.

### 7.5 Nightly reset

The Demo module's timer (default 2:00 in the business's time zone) asks the hub to **reset**: the same run again, except each app is told to `replace` its data, emptying the account's data itself before loading (only the app can do that safely while it holds its databases open). Dates are worked out again at each load, so today's timetable is always today. **Reset now** on the Demo screen does the same at once.

### 7.6 Which accounts

Demo is per account. On a self-hosted server with one account that's the whole install. On hosted, any number of accounts can be demos side by side, which is what per-visitor sandboxes need later (§10).

---
## 8. The load format

### 8.1 Scenario files (in the Demo module)

```
studioappsorg/demo/
  scenario/
    business.yaml       # name, address, time zone, brand, rooms
    people.yaml         # staff, instructors, named journey people, crowd rules
    timetable.yaml      # weekly classes, instructors, rooms, places
    packs.yaml          # class packs and downloads
    journeys/           # J1–J6
    apps/               # anything app-specific: forms, templates, site pages, deals stages
    content/            # blog posts, emails, group posts, mail threads, pose pages (Markdown)
    media/              # images, pose illustrations, built PDFs
  demo/                 # the module: service, screen, scheduler, scenario builder
  sink/                 # mail sink setup (§9)
```

### 8.2 What each app receives

The Demo module turns the scenario into one JSON document per app. **All dates are absolute** by then: the module works out "−45 days at 6:00 am" in the business's time zone at load time, so app loaders never deal with offsets.

```json
{
  "format": 1,
  "business": { "name": "Swan River Yoga", "time_zone": "Australia/Perth", "currency": "AUD" },
  "people":   { "alex": "usr_…", "priya": "usr_…" },
  "refs":     { "members.order.sarah-intro": "ord_…" },
  "records":  { "…": "app-specific, defined in each app's docs/demo-format.md" }
}
```

- `people` maps scenario keys to hub user IDs, so "created by" and "team member" are real people.
- `refs` carries the IDs earlier apps made, for cross-app links.
- `records` is the app's own shape, defined in this repo's `docs/formats/<slug>.md` and versioned by `format`. Each record has a `key`.
- The app answers `{"ids": {"<key>": "<its id>"}, "counts": {…}, "warnings": […]}`.

### 8.3 Rules for every app's loader

- **Writes directly to its own database, inside one transaction**, with the given timestamps (created, sent, paid, attended). This is why back-dated history is easy here and hard through the public API.
- **Refuses** unless the account's data for the app is empty, or the call says `replace` (a reset), in which case it empties the account's data for the app first.
- Answers `GET /_studio/accounts/{a}/demo` with `{"empty": true|false, "format": 1}`, so the hub can check before the first load.
- **Doesn't send anything**: no emails, webhooks or hub events for loaded records (they'd describe the past). The app's normal behaviour starts from the next real change.
- **Fast:** a few seconds for the volumes in §5.
- Advertises itself in the manifest: `"demo": {"format": 1}`. The Demo module skips apps without it and says so.
- **Is tested in its own repo:** the app keeps a copy of its demo document in `tests/demo/`, and a test loads it into an empty account on every build. Change a table, and the app's own checks fail at once; the demo can't quietly break months later. The Demo module's builder has a matching test that its output still validates against each app's format.

### 8.4 Load order

StudioHub (people, business, Appearance) → Contact → Ledger → Members → Bookings → Forms → Campaign → Pages → Groups → Inbox.

Attendance (3 months of classes, credits used, late cancels, renewals) is **simulated in the Demo module** from each crowd member's habits, then handed to Members and Bookings as plain records, with a fixed random seed so every load is identical.

### 8.5 Safe fake data

- All email addresses on `.example` domains (never delivered even without the sink)
- Phone numbers from reserved fictional ranges (AU 0491 570 xxx)
- Company names checked to be fictional; IPs from documentation ranges (192.0.2.x, 198.51.100.x, 203.0.113.x)
- Pose images as illustrations, or licensed photos; no photos of real people without a licence
- Health/injury answers in the new student form kept generic ("lower back — go gently")

---

## 9. Hosted mail sink

One **Mailpit** (MIT licence) at `sink.getstudioapps.com`, run by you, that every demo install sends to. It accepts mail and never delivers it.

| Item | Setting |
|---|---|
| SMTP | Port 587, STARTTLS, username and password required (`--smtp-auth-file`) |
| Credentials | One shared demo login to start; per-install logins later if needed |
| Web page | `https://sink.getstudioapps.com`, behind its own password (`--ui-auth-file`), through Caddy |
| Size | Keeps the newest 20,000 messages (`--max`), so it can't fill the disk |
| Telling installs apart | Each demo's From address (set in Settings > Email) says which install it is; Mailpit searches by it |
| Relay | Off: Mailpit has no way to deliver mail onwards |

**Safety check:** the Demo module's catalog entry names the sink's host (`DEMO_SINK_HOST`, default `sink.getstudioapps.com`). Before loading, and before every reset, the hub tells Demo which mail server the account sends through; if it isn't the sink, the Demo screen says so and won't load. If the sink can't be reached, mail fails and shows in the hub's Needs attention, as any failed mail does; nothing falls back to real sending.

`sink/` in the repo holds a `docker-compose.yml`, the Caddy site block and a one-page setup guide, so it can also run beside StudioHub on a single demo server.

---

## 10. Hosting the public demo

### Stage 1: your demo server

- A VPS with StudioHub, every app and Demo installed from the catalog (the same images customers get)
- `demo.getstudioapps.com`, sample business loaded, nightly reset
- After each app release, update and press **Reset now**: the demo doubles as a smoke test of every loader

### Stage 2: per-visitor sandboxes (hosted, later)

- "Try the demo" on getstudioapps.com makes a new hosted account with Demo on, signs the visitor in as its Owner, and deletes it after 24 hours of inactivity
- Nothing new in the apps: it's the Demo module on many accounts. Here the visitor can safely be the Owner of their own throwaway account

---

## 11. Later: guided tour

Not in the first build. Each app's numbered "How To" side panel could carry demo tasks on demo accounts, for example in Bookings: open today's timetable, see who's booked, open Thursday's full Power class and its waiting list. The StudioHub home could show a "Start here" card with the journeys.

---

## 12. Iterations

**13 iterations**, in four groups. D1–D3 come first; the app loaders (D5–D12) don't depend on each other and can be built in any order once D1 is in.

### Foundation

| # | Repo | Work | Done when |
|---|---|---|---|
| D1 | studio_hub | Demo API for the Demo app (status, runs, end); sink check; empty check and backup on first load; demo people (no invites, can't change their password); business settings; calls each app's `demo/load` in order, passing IDs on, with `replace` on a reset; result log; notice in the StudioHub bar; `demo` and `demo_module` in the manifest. **Built: StudioHub 0.10.0** | A test app's loader is called with its document; reset replaces; notice shows |
| D2 | demo (new) | Mail sink: Mailpit `docker-compose.yml`, Caddy site block, setup guide | You can deploy `sink.getstudioapps.com` from the guide |
| D3 | demo | The Demo module: service meeting the app contract, Demo screen (status, apps to fill, sink check, Load, Reset now, last result), nightly timer, scenario builder (relative dates → absolute, per-app documents), attendance simulation, Dockerfile and Release workflow, catalog entry | Loads the hub's parts and a stub app on a dev install |

### Content

| # | Repo | Work |
|---|---|---|
| D4 | demo | The yoga studio: business, timetable, packs, people and crowd habits, journeys J1–J6, Yoga Basics and 36 pose pages, blog posts, campaign emails, Series and Notifications text, mail threads, media |

### App loaders

Each: `GET` and `POST /_studio/accounts/{a}/demo[/load]`, `"demo": {"format": 1}` in the manifest, the test with its own copy of the document, and a release. The format itself is in this repo's `docs/formats/<slug>.md`.

| # | Repo | Loads |
|---|---|---|
| D5 | contact | People, companies, tags, deals and stages, notes, timeline entries, follow-up sequences and their steps |
| D6 | ledger | AU entity and its settings, customers, invoices, quotes, bills, payments, stock, bank lines, tasks, document templates |
| D7 | members | Packs and downloads, members, orders, access and expiry, renewals; plus checking that an active pack can open downloads (§6) |
| D8 | bookings | Team members, rooms, groups, timetable, sessions, places and attendance, cover, waiting lists, one-to-one bookings |
| D9 | forms | Forms and their submissions |
| D10 | campaign | Lists, subscribers, sent campaigns with their stats, draft and scheduled campaigns, the Series, Notifications templates |
| D11 | pages | Site, brand, pages and sections, blog posts, visits |
| D12 | inbox | Mailboxes and threads (through Stalwart's own import) |

### Finish

| # | Repo | Work |
|---|---|---|
| D13 | studio_hub, demo | Demo in the hub catalog; end-to-end run on a fresh install with the sink: load, check every app and journey, reset, load again; fix what it finds; set up `demo.getstudioapps.com` |

Class credits (§6) and Groups follow separately; the demo picks them up when they exist.

---

## 13. Open questions

1. **Downloads after a pack expires:** stay open once unlocked, or lock until the member renews? (Draft: lock again.)
2. **Unlimited month** and **casual drop-in:** include, or packs only?
3. **Pack income:** income when sold (simple), or released as credits are used (needs Ledger support)?
4. **Demo logins on the login page:** shown automatically on demo accounts, or kept off so you hand them out yourself?
5. **Hosted:** offer Demo on hosted accounts now, or only on your demo server until sandboxes?
6. **Stripe test keys:** put your test keys in Members on the demo server so checkout works end to end, or leave payments off?
