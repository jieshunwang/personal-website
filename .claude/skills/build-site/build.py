"""Build site/index.html and site/music.html from content.md. Same input, same output."""
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PAGES = {"Tech": "index.html", "Music": "music.html"}
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")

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
<nav class="toggle">
{toggle}</nav>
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
    return block(name, p(paras(text)), "prose lead")


def coming_up(name, text):
    [(title, body)] = split(text, 3)[1]
    *facts, link = lines(body)
    return f'<section class="show">\n<h2>{escape(name)}</h2>\n<h3>{inline(title)}</h3>\n{p(facts)}{button(link)}</section>\n\n'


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
    return block(name, ul("services", items(text)))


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
    "All productions": credits,
    "Training and tools": pairs,
    "Contact": contact,
}


def build(content):
    """Return {filename: html} for the text of content.md."""
    content = re.sub(r"<!--.*?-->\n?", "", content, flags=re.S)
    parts = dict(split(content, 1)[1])
    name, *toggle = lines(parts["Shared"])
    pages = {}
    for page, filename in PAGES.items():
        intro, sections = split(parts[page], 2)
        title, description, role, *facts, cta = lines(intro)
        out = HEAD.format(
            title=escape(title.replace("title: ", "", 1)),
            description=escape(description.replace("description: ", "", 1)),
            body=page.lower(),
            toggle="".join(
                inline(t, ' aria-current="page"' if f"({filename})" in t else "") + "\n" for t in toggle
            ),
        )
        out += f'<section class="hero">\n<h1>{escape(name)}</h1>\n<p class="role">{inline(role)}</p>\n{p(facts)}{button(cta)}</section>\n\n'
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
