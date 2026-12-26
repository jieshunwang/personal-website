# Style guide

The look of the site and the rules behind it. Exact values live in `site/style.css`, mostly as variables at the top.

## Character
One person, two sides. Both pages share the same bones. Tech is cleaner, Music is warmer. The words and credits do the work, so decoration stays minimal.

## Colour
| Variable | Used for |
|---|---|
| `--ground` | Page background: warm cream on Music, near-white on Tech |
| `--ink` | Main text and the selected side of the toggle |
| `--muted` | Dates, companies and other supporting text |
| `--line` | Thin dividers |
| `--accent` | Forest green, the only accent: links, buttons, bullets and the "Coming up" panel |

- To change the accent, edit `--accent` once. White text on it, and it on both backgrounds, need a contrast of at least 4.5:1.
- Never add a second accent colour.

## Type
- Serif (`--serif`) for the name, headings, opening paragraph and show titles. System sans (`--sans`) for everything else.
- Show titles are italic.
- Both use fonts already on the visitor's device, so nothing is downloaded.
- Sentence case everywhere. No all-caps labels.

## Layout
- One centred column. Section names sit on the left with content on the right, and stack on phones.
- Compact: small text sizes and tight gaps, so a visitor sees the role, the intro and the first section without scrolling far.
- A slim top bar stays visible while scrolling: name on the left, Tech | Music toggle in the exact centre, profile links as icons on the right. Each icon also carries its name for screen readers.
- Thin lines separate sections. No cards, shadows or gradients.
- The "Coming up" panel is the one block of solid colour. Keep it that way so it stands out.

## Motion
- Switching pages slides the toggle's pill across while the content fades and shifts the same way: right for Music, left for Tech. It takes about a third of a second.
- This is the only animation. It is pure CSS, and older browsers switch instantly.

## Accessibility
- Every link and button shows a visible outline when reached by keyboard.
- Pages work at 390px wide with no sideways scrolling.
- Smooth scrolling and the page animation turn off for people who prefer reduced motion.
