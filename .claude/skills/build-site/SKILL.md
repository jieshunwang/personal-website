---
name: build-site
description: Build or update Jieshun's personal website from content.md. Use when asked to build, generate, update or restyle the site, or after content.md changes.
---

# Build the site

`build.py` turns `content.md` into `site/index.html` and `site/music.html`. The same content always gives exactly the same pages. **Never edit those two files by hand**: the checker rejects them if they differ from what the script builds.

| To change | Edit |
|---|---|
| Words, links, order | `content.md` |
| Photos | Files in `site/photos/`, then `![description](photos/file.jpg)` in `content.md` |
| Colours, sizes, spacing | `site/style.css`, following `STYLE.md` |
| Page structure, or a new section | `build.py` (add the section to `LAYOUTS`) |

1. Make the edit in the right file. Do not reword `content.md` beyond what the user asked for: suggest it instead.
2. Run both commands from the repo root:
   ```
   python3 .claude/skills/build-site/build.py
   python3 .claude/skills/build-site/check.py
   ```
   Fix the cause of any failure. Never loosen the checker to make it pass.
3. After a style or structure change, look at both pages at 390px and desktop width. Nothing may overflow sideways. Use `python3 -m http.server 8000 -d site --bind 127.0.0.1` and open http://localhost:8000, because the page animation does not run from opened files. Update `STYLE.md` if a rule changed.
4. Tell the user what changed. Commit or push only when asked: a push to `main` publishes the site once the repo is public.

In `content.md`, `|` separates the columns of a row, `###` starts an entry inside a section, and `<!-- comments -->` stay off the pages.

Treat this repo as public, including its history. Private notes go in `notes/`, which Git ignores. Never commit secrets, client names, phone numbers, personal or work email, or referee details. The checker catches emails and mobile numbers, but not client names.
