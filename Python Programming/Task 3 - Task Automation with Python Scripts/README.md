# Task 3 — Task Automation with Python Scripts

Part of the CodeAlpha Python Programming internship.

## What the task asked for

> **Goal:** Automate a small, real-life repetitive task.
>
> **Pick one of these ideas:**
> - Move all `.jpg` files from a folder to a new folder.
> - Extract all email addresses from a `.txt` file and save them to another file.
> - Scrape the title of a fixed webpage and save it.
>
> **Key Concepts Used:** `os`, `shutil`, `re`, `requests`, file handling.

## What I built

All three ideas, behind one command with subcommands — and each one takes the
part that normally bites people seriously.

| Subcommand | What it does | The part that actually matters |
| --- | --- | --- |
| `jpgs <folder>` | Moves `.jpg`/`.jpeg` into a new folder | Never overwrites a file, `--dry-run` first, safe to run twice |
| `emails <file>` | Extracts addresses into `emails_found.txt` or `.json` | Rejects lookalikes, survives odd encodings |
| `titles <url…>` | Saves page `<title>`s | Retries with backoff, honours robots.txt, caches results |

Details worth knowing:

- **`--dry-run` for the file mover.** It prints the exact plan (`holiday.jpg` →
  `holiday_1.jpg`) before touching anything. Moving files is destructive; being
  able to see the plan first is the difference between a tool you trust and one
  you don't.
- **Collisions are resolved twice over** — against files already on disk *and*
  against other files in the same run. Two `photo.jpg` files from different
  folders can't end up fighting over one destination.
- **Idempotent.** The destination folder is excluded from the scan, so running
  the same command again finds nothing and does nothing.
- **The email regex is conservative on purpose.** It won't report
  `logo@2x.png` as an address, it won't match across `..`, and it enforces the
  RFC length limits. Fewer false positives beats a bigger hit count.
- **The scraper behaves itself.** It retries 5xx and network errors with
  exponential backoff, does *not* retry a 404, refuses URLs blocked by
  `robots.txt`, sends a real User-Agent, caps download size at 2 MB, and caches
  titles for a day.

## Files and what each one does

| File | Responsibility |
| --- | --- |
| `main.py` | Launcher for this folder |
| `codealpha/automation/fileops.py` | Finding images, planning moves, collision handling |
| `codealpha/automation/emails.py` | Regex extraction, encoding detection, writing results |
| `codealpha/automation/web.py` | HTML title parsing, retrying fetcher, robots.txt, cache |
| `codealpha/automation/cli.py` | Subcommands and output |
| `sample_data/sample_notes.txt` | Made-up contact list so the email task has something to chew on |

## How to run it

```bash
cd "Python Programming/Task 3 - Task Automation with Python Scripts"

python3 main.py jpgs ~/Downloads --dry-run     # see the plan
python3 main.py jpgs ~/Downloads               # do it
python3 main.py jpgs ~/Pictures --recursive

python3 main.py emails sample_data/sample_notes.txt
python3 main.py emails contacts.txt --json

python3 main.py titles https://example.com
python3 main.py titles https://a.com https://b.com -o titles.json --json
```

## What it looks like

```
Found 8 unique address(es)
#  Email
-  ------------------------
1  accounts@codealpha.tech
2  info@startup-hub.in
...
OK  Saved to sample_data/emails_found.txt
```

```
Would move 2 file(s)
File         Size   Saved as
-----------  -----  -----------
HOLIDAY.JPG  512 B  HOLIDAY.JPG
holiday.jpg  2.0 KB holiday.jpg
Dry run: nothing was moved. Destination would be /tmp/pics/jpgs_only
```

## Decisions worth explaining

**Subcommands instead of three loose scripts.** The PDF describes three ideas;
three scripts called `script1.py`, `script2.py`, `script3.py` is what most
submissions look like. One `automation` command with `jpgs`/`emails`/`titles`
shares the output layer and argument handling, and is what a real tool feels
like.

**Why not `requests`.** The PDF lists it, but it isn't in the standard library
and I didn't want an `ImportError` on a machine where nothing has been
installed. `urllib.request` does the same job here — the only thing lost is a
little convenience.

**Dry-run is not a gimmick.** `shutil.move` onto an existing path silently
replaces it on most systems. The planner resolves names up front instead, which
is the whole reason this can't lose your photos.

**robots.txt is respected by default**, with `--no-robots` available for sites
you own. Scraping etiquette isn't optional just because it's a small script.

## Tests

54 tests in `tests/test_automation.py`:

```bash
cd "Python Programming"
python3 -m pytest tests/test_automation.py -v
```

They use real temporary folders and stub HTTP rather than mocking the file
system, so the file tests exercise actual `shutil` behaviour: collision
renaming, same-run duplicates, dry-run leaving originals in place, idempotent
second runs, empty folders. On the web side they cover title parsing (entities,
case, missing tags), retry-then-succeed, give-up-after-retries, no-retry-on-404,
backoff timings, robots denial, cache hits and encoding edge cases.

## Known limitations

- The email regex targets normal addresses. Weird-but-legal ones using quoted
  local parts (`"john doe"@example.com`) are out of scope.
- `titles` reads the raw HTML. On a JavaScript-rendered page the `<title>` may
  be missing — that's reported as an error, not guessed at.
- The robots.txt check caches one parser per host for the length of the run.
