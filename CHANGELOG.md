# Changelog

## 0.3.0

- **Inbox's calendars and files** (Inbox 0.11.0): Swan River Yoga's team meeting is in hello@'s
  calendar every Monday, the studio is closed for a deep clean one afternoon, Priya has physio and
  a training day, and Jordan the month-end books. hello@'s files have the weekly timetable, six pose
  sheets, the cancellation and first-class policies and some social media ideas; Priya has her
  class plan. Instructors' classes reach their calendars from Bookings itself. Format:
  `events` and `files` in `docs/formats/inbox.md`.

## 0.2.9

- The Members' Circle's third rule is one rule again (its comma had split it in two).

## 0.2.8

- **Groups joins the demo** (Groups 0.5.0): Swan River Yoga's public *Studio News* group, readable
  without signing in, and the *Members' Circle*, opened by every class pack in Members and holding
  every member with an active pack. Posts, replies, likes, an inversions workshop and a picnic in
  its Events; Sarah's first-headstand post; and one lapsed member's old post, shown as Deleted
  account. Sample data format: `docs/formats/groups.md`; the posts are in `content/groups.yaml`.

## 0.2.7

- Swan River Yoga tells Bookings (0.28.0) that its staff are Instructors.

## 0.2.6

- Swan River Yoga's **classes take a class from a pack** (Bookings 0.26.0 and Members 0.11.0):
  every place says whether its class is held, used or given back, and Members shows the same
  classes on each member's pack. Sarah has one class left and one held for Monday's Vinyasa.
- **Tuesday's full Power class has a waiting list**: someone cancelled an hour ago, so their place
  is offered to Liam until a couple of hours from the load; Nadia and another wait behind him.
- **Instructors have calendar links**, and Priya and Mei get the weekly email of their classes.

## 0.2.5

- The yoga packs **give classes** in Members (0.7.0 and later): 3, 5, 10 or 20, or unlimited for the
  unlimited month, lasting as long as the pack. Members shows Sarah her classes left.

## 0.2.4

- Swan River Yoga **says what it sells** in Members (0.6.0 and later): classes first, then digital
  products, so Members offers class packs first and says "classes" to members. Its packs say which
  template they fit: the intro pack is an Intro offer, the unlimited month an Unlimited membership,
  the rest Class packs.

## 0.2.3

- Priya, the studio manager, is a **Manager** in Bookings (0.22.0 and later): she sees and runs
  everyone's bookings and classes, and books from Who's free. The rest of the team see everyone's
  calendar too, through Bookings' team calendar.

## 0.2.2

- The website's prices link to Members' real pack pages (`/members/my/p/<slug>`); they pointed at
  `/members/p/…`, which doesn't exist.
- The Demo screen's logins say where members sign in: `/members/my/signin`.

## 0.2.1

- **Ledger loads on a real server.** Its document now names the staff who sign in (the studio's
  manager first), which Ledger builds the books as. Before, Ledger refused the load with "The
  sample data needs a member of staff who signs in".
- Inbox 0.4.1 puts the sample's mail domain under the server's own address, since the mail server
  refuses `swanriveryoga.example`.

## 0.2.0

- **Its own mail sink.** Mailpit now runs inside Demo, so there's nothing to set up for email:
  loading the sample business points the account's email at Demo's sink (StudioHub does it, on
  every load and reset), and nothing the demo sends reaches anyone. No sink server, DNS, Caddy site
  or passwords. Mailpit is fetched when the image is built and checked against its release
  checksum.
- **Email the demo sent**, on the Demo screen: newest first, searchable, each email shown as it
  arrived (in a sandboxed frame), with Delete all. Only the Owner sees it.
- `DEMO_SINK_HOST` is gone; `DEMO_SINK_PORT` and `DEMO_SINK_MAX` replace it. Needs StudioHub 0.11.0.

## 0.1.0

- **The Demo module:** a StudioHub app (`demo_module`) with one screen for the account's Owner:
  whether email goes to the mail sink, which apps will get sample data, the demo logins and their
  password, **Load the sample business** (type the account's name to confirm), **Reset now**, the
  nightly reset time, and what happened on each run.
- **Swan River Yoga:** the business, staff and instructors, 25 classes a week, class packs and
  downloads, and a simulated year: members join, buy packs, come to the classes they like and
  renew or lapse; the last 12 weeks are real sessions with who came, and the next 4 weeks are
  booked. The journeys (Sarah, Daniel, Grace, the workplace deal, a covered class, a full class
  with a waiting list) are written in on top.
- **The nightly reset**, once a day at the chosen time in the business's time zone.
- **The mail sink** setup (`sink/`): Mailpit, accepting mail and never delivering it.
- **Sample data for every app**, each in a documented format (`docs/formats/`): Contact (people,
  companies, deals, activities, sequences), Ledger (a year of double-entry books built through
  Ledger itself), Members (packs, orders, downloads), Bookings (team, rooms, timetable, sessions,
  places, appointments), Forms (four forms and six months of answers), Campaign (lists, six months
  of newsletters, bounces and unsubscribes), Pages (the studio's website and blog, and six months
  of visits) and Inbox (a shared hello@ and two months of mail). Groups joins when it ships.
- Needs StudioHub 0.10.1 or later, and these app versions (older ones are skipped): Contact 0.5.0,
  Ledger 0.20.0, Members 0.5.0, Bookings 0.21.0, Forms 0.17.0, Campaign 0.17.0, Pages 0.34.0 and
  Inbox 0.4.0.
