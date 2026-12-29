"""Build site/index.html and site/music.html from content.md. Same input, same output."""
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PAGES = {"Tech": "index.html", "Music": "music.html"}
PHOTO = re.compile(r"!\[([^\]]+)\]\(([^)\s]+)\)")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")

# Icon shapes for links in the top bar, from Simple Icons (CC0). Any other link shows its name.
ICONS = {
    "LinkedIn": "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z",
    "GitHub": "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12",
    "YouTube": "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z",
}

HEAD = """<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src 'self'; media-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="style.css">
</head>
<body class="{body}">

<header class="top">
<span>{name}</span>
<nav class="toggle">
{toggle}</nav>
<div class="links">
{links}</div>
</header>

<main>
"""


def split(text, level):
    """Split markdown at headings of one level into (text before the first, [(heading, body), ...])."""
    parts = re.split(rf"^{'#' * level} (.+)\n", text, flags=re.M)
    return parts[0], list(zip(parts[1::2], parts[2::2]))


def lines(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def items(text):
    return [line[2:] for line in lines(text) if line.startswith("- ")]


def paras(text):
    return [line for line in lines(text) if not line.startswith("- ")]


def inline(text, attrs=""):
    return LINK.sub(rf'<a{attrs} href="\2">\1</a>', escape(text))


def button(line):
    return inline(line, ' class="button"') + "\n"


def icon_link(line):
    label, url = LINK.fullmatch(line).groups()
    if label not in ICONS:
        return inline(line) + "\n"
    svg = f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[label]}"/></svg>'
    return f'<a href="{escape(url)}" title="{label}">{svg}<span class="hidden">{label}</span></a>\n'


def img(alt, src, attrs=' loading="lazy"'):
    return f'<img class="photo" src="{escape(src)}" alt="{escape(alt)}"{attrs}>\n'


def lift_photo(text, attrs=' loading="lazy"'):
    """Return (text without its photo, the photo's HTML or "")."""
    found = PHOTO.search(text)
    return PHOTO.sub("", text), img(*found.groups(), attrs) if found else ""


def p(texts, attrs=""):
    return "".join(f"<p{attrs}>{inline(t)}</p>\n" for t in texts)


def ul(cls, rows, first="span"):
    out = f'<ul class="{cls}">\n'
    for row in rows:
        cells = [inline(cell.strip()) for cell in row.split("|")]
        if len(cells) > 1:
            if not cells[0].startswith("<a"):
                cells[0] = f"<{first}>{cells[0]}</{first}>"
            cells[1:] = [f"<span>{cell}</span>" for cell in cells[1:]]
        out += f"  <li>{' '.join(cells)}</li>\n"
    return out + "</ul>\n"


def block(name, body, cls="", attrs=' class="block"'):
    div = f'<div class="{cls}">' if cls else "<div>"
    return f"<section{attrs}>\n<h2>{escape(name)}</h2>\n{div}\n{body}</div>\n</section>\n\n"


def about(name, text):
    text, photo = lift_photo(text)
    body = p(paras(text))
    if not photo:
        return block(name, body, "prose lead")
    return block(name, f'<div class="prose lead">\n{body}</div>\n{photo}', "beside portrait")


def coming_up(name, text):
    [(title, body)] = split(text, 3)[1]
    body, photo = lift_photo(body, "")
    *facts, link = lines(body)
    return f'<section class="show">\n{photo}<h2>{escape(name)}</h2>\n<h3>{inline(title)}</h3>\n<div>\n{p(facts)}</div>\n{button(link)}</section>\n\n'


def work(name, text):
    body = "".join(
        f"<article>\n<h3>{inline(title)}</h3>\n{ul('facts', paras(part))}{ul('points', items(part))}</article>\n"
        for title, part in split(text, 3)[1]
    )
    return block(name, body)


def pairs(name, text):
    body = "".join(f"<div>\n<h3>{inline(title)}</h3>\n{p(paras(part))}</div>\n" for title, part in split(text, 3)[1])
    return block(name, body, "pairs")


def jobs(name, text):
    body = ""
    for title, part in split(text, 3)[1]:
        before, _, after = ("\n" + part).partition("\n- ")
        body += f"<div>\n<h3>{inline(title)}</h3>\n" + p(paras(before), ' class="muted"')
        body += ul("rows", items("- " + after)) + p(paras("- " + after)) + "</div>\n"
    return block(name, body)


def services(name, text):
    text, photo = lift_photo(text)
    return block(name, ul("services", items(text)) + photo, "beside" if photo else "")


def photos(name, text):
    body = ""
    for row in items(text):
        photo, show, year = row.split(" | ")
        body += f"<figure>\n{lift_photo(photo)[1]}<figcaption><em>{inline(show)}</em> {inline(year)}</figcaption>\n</figure>\n"
    return block(name, body, "photos")


def titles(name, text):
    return block(name, ul("titles", items(text)))


def credits(name, text):
    body = ""
    for i, (title, part) in enumerate(split(text, 3)[1]):
        body += f"<details{'' if i else ' open'}>\n<summary><h3>{inline(title)}</h3></summary>\n{ul('credits', items(part), 'em')}</details>\n"
    return block(name, body, "groups")


def contact(name, text):
    return block(name, p(paras(text)) + ul("links", items(text)), attrs=' class="block contact" id="contact"')


# Which layout each "## " section uses. A new section needs a line here.
LAYOUTS = {
    "About": about,
    "Selected work": work,
    "Skills": pairs,
    "Experience and education": jobs,
    "Coming up": coming_up,
    "Book me for": services,
    "Music direction highlights": titles,
    "Photos": photos,
    "All productions": credits,
    "Training and tools": pairs,
    "Contact": contact,
}


def build(content):
    """Return {filename: html} for the text of content.md."""
    content = re.sub(r"<!--.*?-->\n?", "", content, flags=re.S)
    parts = dict(split(content, 1)[1])
    name, tech, music, *links = lines(parts["Shared"])
    pages = {}
    for page, filename in PAGES.items():
        intro, sections = split(parts[page], 2)
        intro, photo = lift_photo(intro, "")
        title, description, role, *facts, cta = lines(intro)
        out = HEAD.format(
            title=escape(title.replace("title: ", "", 1)),
            description=escape(description.replace("description: ", "", 1)),
            body=page.lower(),
            name=escape(name),
            links="".join(icon_link(link) for link in links),
            toggle="".join(
                inline(t, ' aria-current="page"').replace("</a>", '<span class="line"></span></a>\n')
                if f"({filename})" in t else inline(t) + "\n"
                for t in (tech, music)
            ),
        )
        hero = f'<h1>{escape(name)}</h1>\n<p class="role">{inline(role)}</p>\n{p(facts)}{button(cta)}'
        if photo:
            hero = f"<div>\n{hero}</div>\n{photo}"
        out += f'<section class="hero{" beside" if photo else ""}">\n{hero}</section>\n\n'
        for heading, text in sections:
            if heading not in LAYOUTS:
                raise SystemExit(f'No layout for section "{heading}". Add it to LAYOUTS in build.py.')
            out += LAYOUTS[heading](heading, text)
        pages[filename] = out + "</main>\n\n</body>\n</html>\n"
    return pages


if __name__ == "__main__":
    for filename, html in build((ROOT / "content.md").read_text(encoding="utf-8")).items():
        (ROOT / "site" / filename).write_bytes(html.encode("utf-8"))
        print(f"built site/{filename}")
