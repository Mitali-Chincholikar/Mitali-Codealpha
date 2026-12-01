"""
Pull email addresses out of a text file - CodeAlpha Python Task 3
(Idea 2 of the three the PDF gave)

I used this on a contact list I had saved as .txt. It reads the file, finds
anything that looks like an email, removes duplicates and writes them out one
per line.

Run it:
    python extract_emails.py
    python extract_emails.py sample_data/sample_notes.txt
"""

import os
import re
import sys

# Good enough for normal emails: word chars, dots, +, - before the @,
# then a domain with a dot in it.
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def extract(text):
    found = EMAIL_PATTERN.findall(text)

    # Clean up trailing dots that come from sentences like "mail me at a@b.com."
    cleaned = [e.rstrip(".").lower() for e in found]

    # set() kills duplicates, sorted() makes the output predictable.
    return sorted(set(cleaned))


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        here = os.path.dirname(os.path.abspath(__file__))
        suggestion = os.path.join(here, "sample_data", "sample_notes.txt")
        typed = input("Text file to scan? [Enter = %s]\n> "
                      % os.path.relpath(suggestion)).strip()
        path = typed if typed else suggestion

    if not os.path.isfile(path):
        print("Can't open '%s'." % path)
        return

    with open(path, encoding="utf-8", errors="ignore") as f:
        text = f.read()

    emails = extract(text)

    if not emails:
        print("No email addresses found in that file.")
        return

    out_path = os.path.join(os.path.dirname(os.path.abspath(path)),
                            "emails_found.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(emails) + "\n")

    print("Found %d unique email%s:" % (len(emails), "" if len(emails) == 1 else "s"))
    for e in emails:
        print("  " + e)
    print("\nSaved to %s" % out_path)


if __name__ == "__main__":
    main()
