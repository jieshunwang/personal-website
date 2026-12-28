"""Check that site/ is freshly built, matches content.md exactly, and that no tracked file holds private details."""
import re
import subprocess
import sys
from html.parser import HTMLParser

from build import LINK, PAGES, PHOTO, ROOT, build

PRIVATE = [r"@gmail\.com", r"deloitte\.com", r"(?:\+61|\b0)[ -]?4\d{2}[ -]?\d{3}[ -]?\d{3}\b"]


def norm(text):
    # "#" and "+" stay so that "C#" and "3,000+" differ from "C" and "3,000"
    return re.sub(r"[^\w#+]", "", text).lower()


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.texts, self.links, self.photos, self.assets, self.ids = [], [], [], [], set()
        self.title = self.description = ""
        self.tag = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tag = tag
        self.ids.add(a.get("id"))
        if tag == "a":
            self.links.append(a.get("href", ""))
        elif a.get("src") or a.get("href"):
            self.assets.append(a.get("src") or a["href"])
        if tag == "img":
            self.texts.append(a.get("alt", ""))
            self.photos.append(a.get("src", ""))
        if tag == "meta" and a.get("name") == "description":
            self.description = a.get("content", "")

    def handle_endtag(self, tag):
        self.tag = ""

    def handle_data(self, data):
        if self.tag == "title":
            self.title += data
        elif self.tag not in ("style", "script"):
            self.texts.append(data)


def check(content, html, site):
    """Return the problems for one page. content is its markdown, html its page source."""
    errors, meta, lines, links, photos = [], {}, [], [], []
    for line in re.sub(r"<!--.*?-->", "", content, flags=re.S).splitlines():
        m = re.match(r"(title|description): (.+)", line)
        if m:
            meta[m[1]] = m[2].strip()
            continue
        photos += [url for _, url in PHOTO.findall(line)]
        line = PHOTO.sub(r"\1", line)
        links += [url for _, url in LINK.findall(line)]
        line = LINK.sub(r"\1", re.sub(r"^(#+|-) ", "", line.strip()))
        if norm(line):
            lines.append(line)

    page = Page()
    page.feed(html)
    page_text = norm("".join(page.texts))
    allowed = norm("".join(lines))
    errors += [f"missing from page: {l}" for l in lines if norm(l) not in page_text]
    errors += [f"not in content.md: {t.strip()}" for t in page.texts if norm(t) not in allowed]
    errors += [f"link missing from page: {u}" for u in sorted(set(links) - set(page.links))]
    errors += [f"link not in content.md: {u}" for u in sorted(set(page.links) - set(links))]
    if page.photos != photos:
        errors.append(f"photos differ from content.md: {page.photos} instead of {photos}")
    for key in ("title", "description"):
        if getattr(page, key).strip() != meta.get(key):
            errors.append(f"{key} differs from content.md")
    for url in page.links + page.assets:
        if url.startswith("#"):
            if url[1:] not in page.ids:
                errors.append(f"no section for link: {url}")
        elif not re.match(r"https?:", url) and not (site / url).is_file():
            errors.append(f"file not found: {url}")
    return errors


def private_details(text):
    return [p for p in PRIVATE if re.search(p, text)]


def self_test():
    md = "title: T\ndescription: D\n## Skills\n- C# | 2026\n<!-- hidden -->"
    good = '<title>T</title><meta name="description" content="D"><h2>Skills</h2><b>C#</b> <i>2026</i>'
    assert check(md, good, ROOT) == []
    assert check(md, good.replace("C#", "C"), ROOT) == ["missing from page: C# | 2026"]
    assert check(md, good + "<p>Award winner</p>", ROOT) == ["not in content.md: Award winner"]
    photo = '<img src="content.md" alt="Me">'
    assert check(md + "\n![Me](content.md)", good + photo, ROOT) == []
    assert len(check(md, good + photo, ROOT)) == 2 and len(check(md + "\n![Me](content.md)", good, ROOT)) == 2
    # Split so this file does not trip its own check
    assert private_details("0412 " + "345 678") and private_details("a@" + "gmail.com")
    assert private_details("3,000+ employees, 2024 to 2026") == []


def main():
    self_test()
    content = (ROOT / "content.md").read_text(encoding="utf-8")
    built = build(content)
    sections = re.split(r"^# (\w+)\n", content, flags=re.M)
    parts = dict(zip(sections[1::2], sections[2::2]))
    failed = False
    for name, filename in PAGES.items():
        path = ROOT / "site" / filename
        html = path.read_text(encoding="utf-8") if path.is_file() else ""
        errors = check(parts["Shared"] + parts[name], html, ROOT / "site")
        if html != built[filename]:
            errors.append("out of date or edited by hand: run build.py")
        failed = failed or bool(errors)
        print(f"{filename}: {'FAILED' if errors else 'ok'}")
        for e in errors:
            print("  -", e)
    # Includes new files that are not committed yet, but not ignored ones
    files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"],
                           cwd=ROOT, capture_output=True, text=True, check=True).stdout
    for name in filter(None, files.split("\0")):
        path = ROOT / name
        found = private_details(path.read_text(encoding="utf-8", errors="ignore")) if path.is_file() else []
        if found:
            failed = True
            print(f"{name}: FAILED, private detail matches {found}")
    sys.exit(failed)


if __name__ == "__main__":
    main()
