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

The PDF said pick one, but all three were short once I got going, so I wrote
all three. Each script works on its own.

| Script | What it does |
| --- | --- |
| `move_jpgs.py` | Finds every `.jpg` / `.jpeg` in a folder and moves them into a `jpgs_only` subfolder |
| `extract_emails.py` | Reads a text file, pulls out all email addresses, removes duplicates, saves them one per line |
| `scrape_title.py` | Downloads a webpage and saves its `<title>` to `page_titles.txt` |

There's also a `sample_data/sample_notes.txt` I made up so the email script
has something to work on straight away.

## How to run them

```
cd "Python Programming/Task 3 - Task Automation with Python Scripts"

python3 move_jpgs.py                  # or: python3 move_jpgs.py path/to/folder
python3 extract_emails.py             # or: python3 extract_emails.py some.txt
python3 scrape_title.py               # or: python3 scrape_title.py https://example.com
```

If you just press Enter at the prompt, each script falls back to a sensible
default, so none of them need arguments.

### One note about `requests`

The PDF lists `requests` under key concepts, but it isn't in the standard
library and I didn't want the script to fail with an `ImportError` on a machine
where it isn't installed. So `scrape_title.py` uses `urllib.request` instead —
same job, and nothing to install. If you'd rather use `requests`, the change is
just the two lines that open the page.

## What it looks like

```
$ python3 extract_emails.py sample_data/sample_notes.txt
Found 8 unique emails:
  accounts@codealpha.tech
  info@startup-hub.in
  it.helpdesk@example.com
  j.rao99@gmail.com
  priya.sharma@example.com
  rahul.mehta@example.org
  sneha_d@yahoo.co.in
  support@codealpha.tech

Saved to .../sample_data/emails_found.txt
```

```
$ python3 move_jpgs.py /tmp/photo_test
  moved a.jpg
  moved b.JPG
  moved c.jpeg

Moved 3 files to /tmp/photo_test/jpgs_only
```

```
$ python3 scrape_title.py https://example.com
Fetching https://example.com ...

Title: Example Domain
Saved to page_titles.txt
```

## How each one works

**move_jpgs.py** builds a list of matching filenames with `os.listdir()`, then
calls `shutil.move()` on each. The extension check uses `f.lower()` so `.JPG`
from a phone camera gets picked up too. If a file with the same name is already
in the destination, it becomes `name_1.jpg` instead of overwriting the original.

**extract_emails.py** is mostly one regex:

```python
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
```

Then `set()` removes duplicates and `sorted()` makes the output the same every
run. I lowercase the addresses and strip trailing dots, because a sentence
ending in an email was leaving a `.` stuck to the end of it.

**scrape_title.py** fetches the page, runs a regex for the title tag, then
tidies it up — collapses the whitespace, and runs `html.unescape()` so
`&amp;` becomes `&`. It sends a browser-like `User-Agent` because a few sites
reject requests that don't have one, and it catches the network errors
(`URLError`, `HTTPError`) so a bad link prints a message instead of a traceback.

## What I learned

- `os.path` beats gluing strings with `/` every time — it works on Windows too.
- A regex doesn't have to be perfect. The email one is deliberately simple and
  it caught every address in my sample file.
- Scripts that take an optional argument are much nicer to use than ones that
  demand one. Reading `sys.argv` with a fallback prompt took about four lines.
- Things fail. Folders don't exist, links are dead, the wifi drops. Handling
  that is half of what "automation" actually means.
