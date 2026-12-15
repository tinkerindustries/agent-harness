#!/usr/bin/env python3
"""Refresh third_party/deepseek-docs from the live api-docs.deepseek.com.

Fetches every URL in the site's sitemap, converts each page to Markdown, and
compares the result against the mirror already on disk. Pages are classified
so a reviewer can tell an upstream edit from a conversion artefact:

  unchanged   the conversion matches the mirror exactly
  date-only   only the `fetched:` line moved
  changed     upstream edited the page
  new         the page is not in the mirror yet

A page the mirror holds that the sitemap no longer lists is fetched at its own
address too. It is reported `unlisted` beside its classification while the
site still serves it, and `gone` when the site answers 404. A page the site
replaces with a meta-refresh stub is reported `moved`, with its new address;
when that address is a file on GitHub the page is refreshed from its raw
Markdown there, and otherwise left alone. A gone page stays in the mirror
untouched.

The classification is only worth anything because the converter reproduces
unchanged pages byte for byte. `--verify` asserts exactly that and writes
nothing: run it first, and treat any page that reports `changed` without a
visible upstream reason as a converter bug rather than a docs update.

  refresh.py --verify                    fetch and classify, write nothing
  refresh.py                             fetch, classify, write the mirror
  refresh.py --cache DIR                 reuse (or fill) an HTML cache
"""

import argparse
import html
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import apiconv
import convert as C

BASE = "https://api-docs.deepseek.com"
UA = "agent-harness docs mirror refresh (+https://github.com/tinkerindustries/agent-harness)"

# Pages the mirror keeps by hand. They are never overwritten: faq.md redirects
# to an app on another host and carries a note of ours instead.
HAND_WRITTEN = {"faq"}

# The prompt library renders from /data/prompts.json rather than page markup,
# so the page has no article body to convert. _data/prompts.json and
# prompt-library.md are maintained separately; see the mirror's README.
NO_BODY = {"prompt-library"}

# News posts upstream has retired. The sitemap still lists them and the URLs
# still answer 200, but they render the docs root, so converting one replaces
# the announcement the mirror holds with a copy of index.md. They are skipped
# so the mirror keeps the post.
RETIRED = {"news/news1226", "news/news251201"}

# Fragments the converter faithfully reproduces but which carry no content,
# because the real thing is an interactive widget. Each is rewritten in place
# after conversion so a refresh does not undo the note.
LOCAL_NOTES = [
    (
        "quick_start/token_usage",
        "#### Image Token Calculator\n\nWidth (px)Height (px)\n",
        "#### Image Token Calculator\n\n"
        "The page offers an interactive calculator here, taking a width and a height in\n"
        "pixels. It renders client-side and has no static content, so it is not mirrored.\n",
    ),
]


def fetch(url, cache_path=None):
    if cache_path and os.path.exists(cache_path) and os.path.getsize(cache_path):
        return open(cache_path, encoding="utf-8").read()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = resp.read().decode("utf-8", "replace")
    if cache_path:
        os.makedirs(os.path.dirname(cache_path), exist_ok=True)
        open(cache_path, "w", encoding="utf-8").write(body)
    return body


def sitemap_urls(cache_dir):
    xml = fetch(BASE + "/sitemap.xml", cache_dir and os.path.join(cache_dir, "sitemap.xml"))
    return [m.group(1) for m in re.finditer(r"<loc>\s*([^<\s]+)\s*</loc>", xml)]


def slug(url):
    return url[len(BASE):].strip("/") or "index"


def canonical(url):
    """The page's address as the mirror records it: the sitemap lists pages
    with a trailing slash, the mirror's `source:` lines carry none (the docs
    root keeps its own)."""
    name = slug(url)
    return BASE + "/" if name == "index" else BASE + "/" + name


def render(page, url, fetched):
    body = C.extract_markdown_div(page)
    m = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
    title = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))) if m else ""
    title = title.replace("​", "").strip()
    if "openapi-left-panel__container" in body:
        return apiconv.render_page(page, url, title, fetched)
    return C.convert(page, url, title, fetched)


def moved_to(page):
    """The address a page redirects to, when the site serves a meta-refresh
    stub in place of the page's content."""
    m = re.search(r'<meta[^>]*http-equiv="refresh"[^>]*content="\d+;\s*url=([^"]+)"', page)
    return html.unescape(m.group(1)) if m else None


GITHUB_BLOB = re.compile(r"https://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)$")


def github_raw(blob_url):
    owner, repo, ref, path = GITHUB_BLOB.match(blob_url).groups()
    return "https://raw.githubusercontent.com/%s/%s/%s/%s" % (owner, repo, ref, path)


def from_github(raw, blob_url, fetched):
    """A guide the docs site moved to a GitHub repository, from its raw
    Markdown. The lines above the first heading are the repository's own
    language switcher and back link, and are dropped. Relative links and
    images point into that repository, so they become absolute: the
    repository is off-site, and off-site links stay absolute in the mirror.
    An HTML <img> becomes a Markdown image, as on every converted page."""
    lines = raw.replace("\r\n", "\n").split("\n")
    start = next((i for i, l in enumerate(lines) if l.startswith("# ")), 0)
    body = "\n".join(lines[start:]).strip("\n") + "\n"
    title = lines[start][2:].strip() if lines[start].startswith("# ") else ""
    raw_base = github_raw(blob_url)

    def absolute(target, base):
        if re.match(r"^(https?:|mailto:|#)", target):
            return target
        return urllib.parse.urljoin(base, target)

    body = re.sub(r'<img\b[^>]*?\bsrc=["\']([^"\']+)["\'][^>]*>',
                  lambda m: "![](%s)" % absolute(m.group(1), raw_base), body)
    body = re.sub(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)",
                  lambda m: "%s[%s](%s)" % (m.group(1), m.group(2),
                                            absolute(m.group(3), raw_base if m.group(1) else blob_url)),
                  body)
    body = mirror_style(body)
    return "---\ntitle: %s\nsource: %s\nfetched: %s\n---\n\n%s" % (title, blob_url, fetched, body)


LIST_ITEM = re.compile(r"\s*([-*+]|\d+\.)\s")


def mirror_style(md):
    """Hand-written Markdown in the converter's conventions: an unlabelled
    code fence is labelled `text`, a code fence and a heading have a blank
    line either side, so does a list after a paragraph, a paragraph does not
    start indented, a table's
    separator row is `---` per column, and layout-only <div> wrappers are
    dropped."""
    out, in_fence = [], False
    for line in md.split("\n"):
        stripped = line.strip()
        if stripped.startswith("```"):
            if not in_fence:
                if stripped == "```":
                    line = line.replace("```", "```text", 1)
                out.append("")
                out.append(line)
            else:
                out.append(line)
                out.append("")
            in_fence = not in_fence
            continue
        if not in_fence:
            if re.fullmatch(r"</?div\b[^>]*>", stripped):
                continue
            if re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", stripped):
                line = "| " + " | ".join("---" for _ in stripped.strip("|").split("|")) + " |"
            elif stripped.startswith("#"):
                out += ["", line, ""]
                continue
            elif re.match(r" {1,3}\S", line) and (not out or not out[-1].strip()) \
                    and not LIST_ITEM.match(line):
                line = stripped
            elif re.match(r"([-*+]|\d+\.)\s", line) and out and out[-1].strip() \
                    and not LIST_ITEM.match(out[-1]) and not out[-1].startswith(" "):
                out.append("")
        out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip("\n") + "\n"


def canonical_url(name):
    """The address to fetch a mirror page at, in the sitemap's own form."""
    return BASE + "/" if name == "index" else BASE + "/" + name + "/"


def mirror_pages(mirror):
    """Every converted page the mirror holds, by slug. README.md and the
    `.en.` translations are ours, not upstream pages."""
    names = []
    for root, dirs, files in os.walk(mirror):
        dirs[:] = [d for d in dirs if not d.startswith("_")]
        for f in files:
            if f.endswith(".md") and f != "README.md" and ".en." not in f:
                rel = os.path.relpath(os.path.join(root, f), mirror)
                names.append(rel[:-3].replace(os.sep, "/"))
    return names


def apply_local_notes(name, md):
    for target, stub, replacement in LOCAL_NOTES:
        if name == target and stub in md:
            md = md.replace(stub, replacement)
    return md


def strip_fetched(md):
    return "\n".join(l for l in md.splitlines() if not l.startswith("fetched:"))


def image_refs(md):
    return set(re.findall(r"\]\((?:\.\./)*_img/([^)]+)\)", md))


# Images larger than this are not kept in the mirror. A page links them at
# their upstream address instead, which keeps release-post GIFs and
# screenshots of several megabytes out of the repository.
IMAGE_CAP = 1024 * 1024


def image_size(mirror, name):
    """The image's size in bytes: the mirror's copy if it has one, otherwise
    what the site reports. None when the site does not say."""
    local = os.path.join(mirror, "_img", name)
    if os.path.exists(local):
        return os.path.getsize(local)
    req = urllib.request.Request("%s/img/%s" % (BASE, name), method="HEAD",
                                 headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            length = resp.headers.get("Content-Length")
    except urllib.error.URLError:
        return None
    return int(length) if length and length.isdigit() else None


def link_upstream(md, large):
    """Point every reference to an image in `large` at the site's copy."""
    if not large:
        return md
    return re.sub(r"\]\((?:\.\./)*_img/([^)]+)\)",
                  lambda m: "](%s/img/%s)" % (BASE, m.group(1)) if m.group(1) in large else m.group(0),
                  md)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mirror", default="third_party/deepseek-docs",
                    help="the mirror directory (default: %(default)s)")
    ap.add_argument("--cache", help="directory for fetched HTML, reused across runs")
    ap.add_argument("--fetched", help="the fetched: date to stamp (default: today, UTC)")
    ap.add_argument("--verify", action="store_true",
                    help="classify every page and write nothing")
    args = ap.parse_args()

    if args.fetched:
        fetched = args.fetched
    else:
        import datetime
        fetched = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    mirror = os.path.abspath(args.mirror)
    if not os.path.isdir(mirror):
        sys.exit("no such mirror directory: " + mirror)

    urls = sitemap_urls(args.cache)
    print("sitemap: %d pages\n" % len(urls))

    buckets = {"unchanged": [], "date-only": [], "changed": [], "new": [], "skipped": [],
               "unlisted": [], "moved": [], "gone": []}
    rendered = []
    writes = []

    listed = {slug(u) for u in urls}
    unlisted = sorted(n for n in mirror_pages(mirror)
                      if n not in listed and n not in HAND_WRITTEN and n not in NO_BODY
                      and n not in RETIRED)
    pages = [(u, False) for u in sorted(urls)] + [(canonical_url(n), True) for n in unlisted]

    for url, off_sitemap in pages:
        name = slug(url)
        if name in HAND_WRITTEN or name in NO_BODY or name in RETIRED:
            buckets["skipped"].append(name)
            continue
        cache_path = args.cache and os.path.join(args.cache, name.replace("/", "_") + ".html")
        try:
            page = fetch(url, cache_path)
        except urllib.error.HTTPError as exc:
            if off_sitemap and exc.code == 404:
                buckets["gone"].append(name)
                continue
            raise
        target_url = moved_to(page)
        if target_url:
            buckets["moved"].append("%s -> %s" % (name, target_url))
            if not GITHUB_BLOB.match(target_url):
                continue
            raw = fetch(github_raw(target_url),
                        args.cache and os.path.join(args.cache, name.replace("/", "_") + ".gh.md"))
            md = from_github(raw, target_url, fetched)
        else:
            if off_sitemap:
                buckets["unlisted"].append(name)
            try:
                md = apply_local_notes(name, render(page, canonical(url), fetched))
            except SystemExit as exc:
                print("  ! %s: %s" % (name, exc))
                buckets["skipped"].append(name)
                continue

        rendered.append((name, md))

    # An image's size decides whether a page links it locally or upstream, so
    # images are resolved before any page is classified.
    wanted_images = set()
    for _, md in rendered:
        wanted_images |= image_refs(md)
    sizes = {n: image_size(mirror, n) for n in sorted(wanted_images)}
    large = {n for n, size in sizes.items() if size is not None and size > IMAGE_CAP}

    for name, md in rendered:
        md = link_upstream(md, large)
        target = os.path.join(mirror, name + ".md")
        if not os.path.exists(target):
            buckets["new"].append(name)
        else:
            old = open(target, encoding="utf-8").read()
            if old == md:
                buckets["unchanged"].append(name)
            elif strip_fetched(old) == strip_fetched(md):
                buckets["date-only"].append(name)
            else:
                buckets["changed"].append(name)
        writes.append((target, md))

    for label in ("changed", "new", "skipped", "unlisted", "moved", "gone"):
        for name in buckets[label]:
            print("%-10s %s" % (label, name))
    print("\nunchanged %d | date-only %d | changed %d | new %d | skipped %d"
          " | unlisted %d | moved %d | gone %d"
          % tuple(len(buckets[k]) for k in
                  ("unchanged", "date-only", "changed", "new", "skipped",
                   "unlisted", "moved", "gone")))

    missing = sorted(n for n in wanted_images - large
                     if not os.path.exists(os.path.join(mirror, "_img", n)))
    if missing:
        print("\nimages not in the mirror: %s" % ", ".join(missing))
    oversized = sorted(n for n in large if os.path.exists(os.path.join(mirror, "_img", n)))
    if oversized:
        print("\nimages over the %d-byte cap, to be removed and linked upstream: %s"
              % (IMAGE_CAP, ", ".join(oversized)))

    if not buckets["changed"] and not buckets["new"] and not missing and not oversized:
        print("\nno upstream change beyond the fetched: date")

    if args.verify:
        print("--verify: nothing written")
        return 0

    for target, md in writes:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        open(target, "w", encoding="utf-8").write(md)
    print("\nwrote %d pages to %s" % (len(writes), mirror))

    for name in oversized:
        os.remove(os.path.join(mirror, "_img", name))
        print("removed image %s" % name)

    for name in missing:
        url = "%s/img/%s" % (BASE, name)
        dest = os.path.join(mirror, "_img", name)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = resp.read()
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, "wb").write(data)
            print("fetched image %s (%d bytes)" % (name, len(data)))
        except Exception as exc:  # noqa: BLE001 - report and carry on
            print("could not fetch image %s: %s" % (name, exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
