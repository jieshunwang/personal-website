---
name: build-site
description: Build or update Jieshun's personal website from content.md. Use when asked to build, generate, update or restyle the site, or after content.md changes.
---

# Build the site

`content.md` is the only source of website text. The pages in `site/` are plain HTML that share `style.css`.

1. Read `content.md`. Read `PLAN.md` for design decisions.
2. Read the existing `site/index.html`, `site/music.html` and `site/style.css`. They are the template: keep their structure and classes, and change only what differs from `content.md`. Do not redesign unless asked.
3. Update the pages:
   - `# Tech` goes to `index.html`, `# Music` to `music.html`, `# Shared` to the name and toggle at the top of both.
   - Copy text word for word. Never add, improve or drop wording. If the text needs changing, propose an edit to `content.md` first.
   - `|` separates the columns of a row. Keep the order. Do not print the `|`.
   - Comments in `content.md` are notes. Never put them in a page.
   - The lists under "All productions" are `<details>` groups, with the first one open.
   - No JavaScript, inline styles, external fonts or libraries. The content security policy blocks them.
   - Image `alt` text also comes from `content.md`: add a line for it there.
4. Run `python3 .claude/skills/build-site/check.py`. Fix the pages until both say `ok`. Never loosen the checker to make it pass.
5. Look at both pages at phone width (390px) and desktop width. Nothing may overflow sideways.
6. Tell the user what changed. Commit or push only when asked: a push to `main` publishes the site.

This repo is public, including its history. Every tracked file and commit message can be read by anyone, so private notes go in `notes/`, which Git ignores.

Never commit secrets, client names, phone numbers, personal or work email, or referee details. The checker catches emails and mobile numbers, but not client names.
