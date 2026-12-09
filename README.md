# digi-marketing-ws

A digital marketing studio website with a contact form backed by SQLite.

## Run locally

Run `python3 server.py` with Python 3.10 or later, then open
[http://localhost:3000](http://localhost:3000). The server uses Python's standard
library and requires no package installation.

Set `PORT` to change the port or `AFTERBURN_DATABASE` to change the database
path. The default database is `scratch/inquiries.sqlite3`. The contact form
saves submissions to the database and does not send email.
