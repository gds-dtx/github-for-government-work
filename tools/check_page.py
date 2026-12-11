#!/usr/bin/env python3
"""Checks for the published guide. Each rule names the defect or requirement it guards.

Run: python3 tools/check_page.py [files...]   (defaults to index.html and README.md)
Exit code 1 if any rule fails. Standard library only.
"""
import datetime
import re
import sys
from html.parser import HTMLParser

RULES = []


def rule(fn):
    RULES.append(fn)
    return fn


@rule
def no_email_addresses(name, text):
    """R1: contact is by form only; never publish an email address."""
    hits = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]+", text)
    hits = [h for h in hits if not h.startswith(("git@", "noreply@"))]
    return [f"email address shown: {h}" for h in hits]


@rule
def no_retired_names(name, text):
    """R2: retired or internal-only names must not appear in public files."""
    bad = ["Office of the Chief Data Officer", "OCDO", "Data Management Team", "at DSIT"]
    return [f"retired or internal name used: {b!r}" for b in bad if b in text]


@rule
def no_sensitive_internals(name, text):
    """R3: don't expose internal configuration paths or handling markings."""
    bad = ["OFFICIAL-SENSITIVE", "github-configuration", "access-control/", "terraform/orgs"]
    return [f"internal detail exposed: {b!r}" for b in bad if b in text]


@rule
def https_only(name, text):
    """R4: every link uses https."""
    return [f"insecure link: {u}" for u in re.findall(r'href="(http://[^"]+)"', text)]


class _Ids(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.controls, self.hrefs = set(), [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if a.get("role") == "tab":
            self.controls.append(a.get("aria-controls"))
        if tag == "a" and a.get("href", "").startswith("#"):
            self.hrefs.append(a["href"][1:])


@rule
def page_structure(name, text):
    """R5: every tab has its panel, every in-page link has a target, glossary has at least 10 terms."""
    if not name.endswith(".html"):
        return []
    p = _Ids()
    p.feed(text)
    out = [f"tab controls missing panel #{c}" for c in p.controls if c not in p.ids]
    out += [f"in-page link to missing #{h}" for h in p.hrefs if h and h not in p.ids]
    if len(re.findall(r"<dt>", text)) < 10:
        out.append("glossary has fewer than 10 terms")
    return out


@rule
def sources_fresh(name, text):
    """R6: sources must have been re-checked within 180 days (the page warns after 90)."""
    m = re.search(r'name="sources-checked" content="(\d{4}-\d{2}-\d{2})"', text)
    if not name.endswith(".html"):
        return []
    if not m:
        return ["sources-checked date missing"]
    age = (datetime.date.today() - datetime.date.fromisoformat(m.group(1))).days
    return [f"sources last checked {age} days ago"] if age > 180 else []


@rule
def pages_redirect_wording(name, text):
    """D1: the guide once implied old Pages links redirect. GitHub doesn't redirect Pages; keep that explicit."""
    if not name.endswith(".html"):
        return []
    return [] if "doesn't redirect a Pages site" in text else ["Pages redirect warning missing"]


def check(name, text):
    problems = []
    for fn in RULES:
        problems += [f"{name}: {fn.__name__}: {p}" for p in fn(name, text)]
    return problems


def main(paths):
    problems = []
    for path in paths:
        with open(path, encoding="utf-8") as f:
            problems += check(path, f.read())
    for p in problems:
        print("FAIL", p)
    print(f"{len(RULES)} rules, {len(paths)} files, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["index.html", "README.md"]))
