# Setting up a demo site

How to put Swan River Yoga online for people to try: a StudioHub server with every Studio app
installed, the sample business loaded, and a reset every night. Email needs no setup: Demo brings
its own mail sink, and nothing the demo sends reaches anyone.

## What you need

- **A server:** a fresh Ubuntu or Debian VPS with at least 4 GB of RAM.
- **One DNS name** for the demo, e.g. `demo.yourdomain.com`, as an A record pointing at the server.
- **These versions or later:** StudioHub 0.11.0, Contact 0.5.0, Ledger 0.20.0, Members 0.5.0,
  Bookings 0.21.0, Forms 0.17.0, Campaign 0.17.0, Pages 0.34.0, Inbox 0.4.0 and Demo 0.2.0.
  The catalog already lists them.

## 1. Open the web ports

On the server:

```sh
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

If the server has a firewall group at your provider (Vultr: Products → Firewall), allow inbound
TCP 80 and 443 there too, and leave Inbox's mail ports (25, 465, 587, 993) closed: the demo
doesn't receive mail from outside.

## 2. Install StudioHub

```sh
curl -fsSL https://getstudioapps.com/hub | sudo bash
```

It prints a setup code (also in `/opt/studioapps/studiohub/setup-code`). In a browser, open
`http://<server IP>/?code=<the code>`, typing the `http://`:

1. **Address:** your demo's name, e.g. `demo.yourdomain.com`. The hub checks the DNS, gets its
   certificate and moves you to `https://`.
2. **Account:** business name `Swan River Yoga`; the account name fills itself in
   (`swan-river-yoga`). Note it: you type it to confirm the load. Use your own name, email and a
   strong password: this is the private Owner login.

Skip **Settings → Email**: Demo sets it.

## 3. Install the apps, then Demo

**Apps → Check for new apps and versions**, then install **Contact, Ledger, Members, Bookings,
Forms, Campaign, Pages, Inbox**, and last **Demo**. Don't set any of them up: the demo needs them
empty, and sets Inbox's domain itself.

## 4. Load the sample business

Open **Demo** from the app switcher. Under **The sample business** it shows:

- **OK** · Demo's mail sink is running.
- **8** · apps get sample data.

Press **Load the sample business**, type the account's name, and press **Load it**. It takes a few
minutes. **What happened** then lists each app as `loaded` with its counts (or `skipped` or
`failed`, with the reason). The StudioHub bar shows "Demo · resets daily at 2:00".

Loading points the account's email at Demo's own sink: Settings → Email now shows the Demo
container on port 1025. Leave it that way.

## 5. Check it

Sign in as the demo logins (step 6) in a private window and look around: today's classes in
Bookings, Coastline Engineering's deal in Contact, a year of books in Ledger (as the bookkeeper),
Sarah's pack in Members, the newsletters in Campaign, the website in Pages, hello@ in Inbox.

Everything the demo sends appears on the Demo screen under **Email the demo sent**, and nowhere
else.

## 6. Publish the logins

The Demo screen lists them under **Demo logins**:

| Who | Sign in at | Email | Password or code |
|---|---|---|---|
| Priya Nair, studio manager | StudioHub | `user@swanriveryoga.example` | `demo-studio-2026` |
| Jordan Ellis, bookkeeper (Ledger, read only) | StudioHub | `accounts@swanriveryoga.example` | `demo-studio-2026` |
| Sarah Whitfield, a member | `https://<your demo address>/members/my/signin` | `member@swanriveryoga.example` | code `246810` |

They're everyday roles, demo logins can't change their password, and the nightly reset puts
everything back. Never publish your Owner login.

## Looking after it

- **Nightly reset:** on the Demo screen, under **Nightly reset** (2:00 Perth time to start with).
- **Updates:** update apps and Demo from Apps as usual; the next reset uses them.
- **The first load's backup:** the hub kept a backup of the empty account (Settings → Backups).
  Delete it once you're happy.
- **Stop being a demo:** the button on the Demo screen. The notice and the nightly reset go; the
  data stays. Email still goes to Demo's sink until you change Settings → Email.

## If something goes wrong

| What you see | What to do |
|---|---|
| The browser says it can't connect | Use `http://<server IP>/` with the `http://` until the Address step is done |
| "Demo's mail sink is starting" stays | Restart Demo from Apps; if it stays, the Demo container's log says why |
| "… already has data in this account" | The demo only goes into an empty account: use a new account |
| An app is `skipped` | It's older than the versions above, or not installed: update it, then **Reset now** |
| An app `failed` | Its reason is on the same line; fix it, then **Reset now** |
