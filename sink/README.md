# The mail sink

Every demo of Studio Apps sends its email to one **mail sink**: [Mailpit](https://mailpit.axllent.org)
(MIT licence), which accepts mail like any mail server but **never delivers it anywhere**. You read
what the demos sent on its web page. The Demo module won't load a sample business unless the
account's email goes here (see `../docs/Demo-Design.md` §9).

| | |
|---|---|
| SMTP | `sink.getstudioapps.com`, port 587, STARTTLS, username and password |
| Web page | `https://sink.getstudioapps.com`, with its own username and password |
| Keeps | The newest 20,000 messages; older ones are deleted |
| Delivers | Nothing. There are no relay settings; don't add any |

## Setting it up (once)

On any server with Docker and the Studio Apps edge (`studio-edge`), or any Caddy:

1. **DNS:** point `sink.getstudioapps.com` (an A record, not proxied through Cloudflare, because
   SMTP doesn't pass through Cloudflare's proxy) at the server.
2. **Firewall:** open port 587 (TCP).
3. **Caddy:** with studio-edge, `studioapps site add sink --file Caddyfile.snippet`; with another Caddy, add the block and reload it. Caddy fetches the
   certificate for `sink.getstudioapps.com`; Mailpit uses the same certificate for STARTTLS.
4. **Settings:** copy `.env.example` to `.env`. Check `SINK_CERTS` is the folder where Caddy put
   the certificate (it holds `sink.getstudioapps.com.crt` and `.key`).
5. **Passwords:** make `config/smtp-users` and `config/ui-users`, one `username:password` per
   line (see `config/README.md`). Use different passwords for the two.
6. **Start it:** `docker compose up -d`, then open `https://sink.getstudioapps.com`.
7. **Certificate renewals:** Caddy renews the certificate every couple of months; Mailpit reads it
   when it starts. Restart Mailpit weekly so it always has the current one:

   ```
   0 4 * * 1  cd /opt/studioapps/sink && docker compose restart mailpit
   ```

## Pointing a demo at it

In the demo install's StudioHub, **Settings > Email**:

- Choose **Mail server**
- Server `sink.getstudioapps.com`, port `587`, security STARTTLS
- Username and password: a line from `config/smtp-users`
- From: an address that says which demo this is, such as `demo@swanriveryoga.example`. Mailpit
  can search by it, so you can tell the demos apart.

Then the Demo module's screen shows "Email goes to the mail sink" and lets you load the sample
business. The Demo module's `DEMO_SINK_HOST` (its catalog entry sets it) must be the same host.

## On the demo server itself

For a single demo server, the sink can run on it with no open port and no certificate for SMTP:
`docker-compose.same-server.yml` puts Mailpit on the `studioapps` Docker network with the alias
`sink.getstudioapps.com`, so StudioHub and the apps reach it by that name inside the server and
the Demo module's `DEMO_SINK_HOST` stays as it is. Only its web page goes through Caddy.

1. Install StudioHub first (it makes the `studioapps` network and the shared Caddy).
2. Copy this folder to `/opt/studioapps/sink` and make `config/smtp-users` and `config/ui-users`.
3. `docker compose -f docker-compose.same-server.yml up -d`
4. Give the web page a name: an A record such as `sink.yourdemodomain.com`, and a Caddy site
   `sink.yourdemodomain.com { reverse_proxy mailpit:8025 }`.
5. In StudioHub, Settings > Email: Mail server `sink.getstudioapps.com`, port `587`, security
   None, and a line from `config/smtp-users`.

## Running it beside one demo server instead

The same files work on the demo server itself. Use the server's own name for `SINK_HOST`, or point
Settings > Email at `mailpit` on port 587 if StudioHub and Mailpit share a Docker network (then
STARTTLS isn't needed, so remove `MP_SMTP_REQUIRE_STARTTLS` and the certificate lines). Set the Demo module's `DEMO_SINK_HOST` to the same name.
