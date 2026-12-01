"""Command line front-end for the automation scripts.

One command, three subcommands:

    automation jpgs   <folder>          move .jpg/.jpeg files into a new folder
    automation emails <file>            pull email addresses out of a text file
    automation titles <url> [url ...]   save the <title> of web pages
"""

import argparse
import json
import sys
from pathlib import Path

from ..ui import make_ui
from .emails import scan_file, write_emails
from .fileops import human_size, move_images
from .web import FetchError, TitleClient


def build_parser():
    parser = argparse.ArgumentParser(
        prog="automation",
        description="Task automation scripts - CodeAlpha Python Task 3.",
    )
    sub = parser.add_subparsers(dest="command", metavar="command")

    jpgs = sub.add_parser("jpgs", help="move jpg/jpeg files into a new folder")
    jpgs.add_argument("source", nargs="?", default=".",
                      help="folder to scan (default: current folder)")
    jpgs.add_argument("-d", "--dest", help="destination folder (default: <source>/jpgs_only)")
    jpgs.add_argument("-n", "--dry-run", action="store_true",
                      help="show what would move without moving anything")
    jpgs.add_argument("-r", "--recursive", action="store_true",
                      help="also look inside subfolders")

    emails = sub.add_parser("emails", help="extract email addresses from a text file")
    emails.add_argument("file", help="text file to scan")
    emails.add_argument("-o", "--output", help="where to save (default: <file folder>/emails_found.txt)")
    emails.add_argument("--json", action="store_true", help="save as JSON instead of plain text")

    titles = sub.add_parser("titles", help="fetch and save page titles")
    titles.add_argument("urls", nargs="+", help="one or more URLs")
    titles.add_argument("-o", "--output", default="page_titles.txt",
                        help="output file (default: page_titles.txt)")
    titles.add_argument("--json", action="store_true", help="save as JSON")
    titles.add_argument("--no-robots", action="store_true",
                        help="ignore robots.txt (only do this for sites you own)")
    titles.add_argument("--timeout", type=float, default=8.0, help="per-request timeout")
    titles.add_argument("--retries", type=int, default=3, help="attempts per URL")
    titles.add_argument("--no-cache", action="store_true", help="bypass the title cache")

    return parser


# ------------------------------------------------------------------- commands

def cmd_jpgs(args, ui):
    try:
        result = move_images(args.source, dest=args.dest, dry_run=args.dry_run,
                             recursive=args.recursive)
    except NotADirectoryError as exc:
        ui.error(str(exc))
        return 2

    if not result.moved and not result.skipped:
        ui.info("No .jpg or .jpeg files found in %s." % args.source)
        return 0

    rows = []
    for src, dst in result.moved:
        # After a real move the file lives at dst; in a dry run only src exists.
        for candidate in (dst, src):
            try:
                size = human_size(candidate.stat().st_size)
                break
            except OSError:
                size = "-"
        rows.append((src.name, size, dst.name))

    ui.table(["File", "Size", "Saved as"], rows,
             title="%s %d file(s)"
                   % ("Would move" if result.dry_run else "Moved", len(rows)))

    for src, reason in result.skipped:
        ui.warn("Skipped %s: %s" % (src.name, reason))

    if result.dry_run:
        ui.dim("Dry run: nothing was moved. Destination would be %s" % result.dest)
    else:
        ui.success("Done. %d file(s) are now in %s"
                   % (result.moved_count, result.dest))
    return 0


def cmd_emails(args, ui):
    path = Path(args.file)
    if not path.is_file():
        ui.error("Can't read %s" % path)
        return 2

    addresses = scan_file(path)
    if not addresses:
        ui.info("No email addresses found in %s." % path)
        return 0

    ui.table(["#", "Email"], [(i, a) for i, a in enumerate(addresses, 1)],
             title="Found %d unique address(es)" % len(addresses))

    out = Path(args.output) if args.output else path.parent / "emails_found.txt"
    if args.json:
        out = out.with_suffix(".json")
        out.write_text(json.dumps(addresses, indent=2) + "\n", encoding="utf-8")
    else:
        write_emails(out, addresses)

    ui.success("Saved to %s" % out)
    return 0


def cmd_titles(args, ui):
    client = TitleClient(respect_robots=not args.no_robots,
                         timeout=args.timeout, retries=args.retries)
    results = client.titles(args.urls, use_cache=not args.no_cache)

    rows = []
    for result in results:
        if result.ok:
            status = "cached" if result.from_cache else "fetched"
            rows.append((result.url, result.title, status))
        else:
            rows.append((result.url, "-", "failed"))

    ui.table(["URL", "Title", "Status"], rows, title="Page titles")

    usable = [r for r in results if r.ok]
    if not usable:
        ui.error("No titles could be fetched.")
        for result in results:
            if result.error:
                ui.dim("%s: %s" % (result.url, result.error))
        return 1

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.json:
        payload = [
            {"url": r.url, "title": r.title, "error": r.error,
             "from_cache": r.from_cache}
            for r in results
        ]
        out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    else:
        lines = ["%s  |  %s" % (r.title, r.url) for r in usable]
        out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    ui.success("Saved %d title(s) to %s" % (len(usable), out))
    return 0


COMMANDS = {"jpgs": cmd_jpgs, "emails": cmd_emails, "titles": cmd_titles}


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    ui = make_ui()
    ui.title("TASK AUTOMATION",
             "CodeAlpha Python Task 3 - %s" % args.command)

    try:
        return COMMANDS[args.command](args, ui)
    except FetchError as exc:
        ui.error(str(exc))
        return 1
    except KeyboardInterrupt:      # pragma: no cover
        ui.warn("Interrupted.")
        return 130


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
