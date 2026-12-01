"""
Save the title of a webpage - CodeAlpha Python Task 3
(Idea 3 of the three the PDF gave)

I used urllib from the standard library instead of requests, so there is
nothing to pip install before running it.

Run it:
    python scrape_title.py
    python scrape_title.py https://example.com
"""

import html
import re
import sys
import urllib.error
import urllib.request

TITLE_PATTERN = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
OUT_FILE = "page_titles.txt"


def fetch_title(url):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    # Some sites block requests that don't look like a browser.
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; CodeAlpha-intern-task)"},
    )

    with urllib.request.urlopen(request, timeout=10) as response:
        page = response.read().decode("utf-8", errors="ignore")

    match = TITLE_PATTERN.search(page)
    if not match:
        return None

    # Strip newlines/extra spaces and fix things like &amp;
    title = re.sub(r"\s+", " ", match.group(1)).strip()
    return html.unescape(title)


def main():
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        typed = input("Which page? [Enter = https://example.com]\n> ").strip()
        url = typed if typed else "https://example.com"

    print("Fetching %s ..." % url)

    try:
        title = fetch_title(url)
    except urllib.error.HTTPError as e:
        print("The site answered with an error: %s" % e.code)
        return
    except urllib.error.URLError as e:
        print("Couldn't reach it. Are you online? (%s)" % e.reason)
        return
    except Exception as e:
        print("Something went wrong: %s" % e)
        return

    if not title:
        print("That page doesn't seem to have a <title> tag.")
        return

    print("\nTitle: %s" % title)

    with open(OUT_FILE, "a", encoding="utf-8") as f:
        f.write("%s  |  %s\n" % (title, url))
    print("Saved to %s" % OUT_FILE)


if __name__ == "__main__":
    main()
