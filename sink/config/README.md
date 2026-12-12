Put two files here (they're ignored by Git, because they hold passwords):

- `smtp-users`: who may send to the sink. One `username:password` per line.
- `ui-users`: who may open the web page. One `username:password` per line.

Passwords may be plain text or bcrypt hashes. A bcrypt hash keeps the file safe to look at:

    htpasswd -nbB demo 'a long random password'
