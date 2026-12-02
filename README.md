# Poetry

A random poem, straight in your terminal.

```bash
nc aurelien-b.fr 1234
```

That's it. No website, no account, just `nc` and a bit of poetry.

---

## Read a poem

```bash
nc aurelien-b.fr 1234
```

Each connection displays a random poem picked from [`poemes.txt`](poemes.txt).

## Submit a poem

### Option 1: straight from your terminal

```bash
printf "First line\nSecond line\n\nNew stanza\n\n— Your Name, 2026" | nc aurelien-b.fr 1235
```

Or with a file:

```bash
cat my_poem.txt | nc aurelien-b.fr 1235
```

Or with a heredoc:

```bash
nc aurelien-b.fr 1235 <<EOF
First line
Second line

New stanza

— Your Name, 2026
EOF
```

Your poem is queued, reviewed, then added if approved.

> If the command hangs after sending, add the `-N` option: `nc -N aurelien-b.fr 1235`.

**Limits**: 2000 bytes, 30 lines, 120 characters per line, one submission per minute.

### Option 2: via a Pull Request

1. Fork the repository.
2. Add your poem at the end of `poemes.txt`, separated from the previous one by a `---` line.
3. Open a Pull Request.

## `poemes.txt` format

Poems are separated by a line containing only `---`. The title goes on the first line, then the text, then the signature.

```text
Poem title

First line
Second line

Second stanza

Author name, 2026
---
Another poem
...
```

## Rules

- Original poems, or public domain works (with the author credited).
- No hateful, discriminatory or illegal content.
- No control characters or ANSI escape sequences: they are automatically stripped.
- Moderation reserves the right to reject any poem.

## Run your own instance

```bash
git clone git@github.com:oFunkie/poetry.git
cd poetry
python3 server.py          # reading, port 1234
python3 submit_server.py   # submissions, port 1235
```

Example systemd service (`/etc/systemd/system/poetry-submit.service`):

```ini
[Unit]
Description=Poetry submission server
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/poetry
ExecStart=/usr/bin/python3 /home/ubuntu/poetry/submit_server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now poetry-submit
```

## Upcoming ideas

- [ ] Poem of the day
- [ ] Poem voting
- [ ] Theme of the month
- [ ] Public stats

Got an idea? Open an issue.

## License

The code is under the MIT license. Poems remain the property of their authors.
