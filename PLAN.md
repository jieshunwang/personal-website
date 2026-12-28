# Personal website plan

This repo is public. Private notes go in `notes/`, which Git ignores.

## Goals
- Show my experience in tech and music on one site.
- Tech page: job offers. Music page: gig bookings.

## Decisions
- Two pages with a Tech | Music toggle: `index.html` (clean, minimal) and `music.html` (warm, artistic).
- Compact layout, cream background, charcoal text, one forest green accent, serif headings. Details in `STYLE.md`.
- Plain HTML and CSS. No JavaScript, trackers, external fonts or libraries.
- Show photos only with the photographer's permission. Otherwise link to the show's page.

## How it fits together
| Piece | Where |
|---|---|
| Website text, the only source | `content.md` |
| Photos | `site/photos/`, placed from `content.md` |
| Look and style rules | `STYLE.md` |
| Skill and script that build the pages | `.claude/skills/build-site/` |
| Checker | `.claude/skills/build-site/check.py` |
| Finished pages, never edited by hand | `site/` |
| Publishing | `.github/workflows/publish.yml` checks, then deploys `site/` to GitHub Pages |

To change the site: edit `content.md`, ask Claude to "build the site", review, commit and push.

## Security
- No secrets are needed: the workflow uses GitHub's short-lived token, and only the deploy job can publish.
- Actions are GitHub's own, pinned to exact commits.
- The pages have no forms, scripts or cookies, and a content security policy blocks anything not served from the site.
- The checker rejects personal emails and mobile numbers in any tracked file.

## Custom domain, when ready
Page links are relative, so no code changes are needed.
1. Verify the domain in GitHub account settings, under Pages. This stops anyone else claiming it.
2. Set the domain in this repo's settings, under Pages. No `CNAME` file is needed with this workflow.
3. At the registrar, point the domain at GitHub Pages using the records in GitHub's guide. Do not use a wildcard record.
4. Turn on "Enforce HTTPS".

Until then, the published address is `jieshunwang.github.io/personal-website/`. It redirects to the new domain afterwards.

## Next
- Recordings
- Custom domain and a matching email address
- A Projects section
- Possibly a shop, hosted by Shopify and linked from here
