# mf-news-image

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/jonatanfelix/mf-news-image/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/jonatanfelix/mf-news-image/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A newspaper front page for Friday 27 November 2026: 20 consequential stories
from 10 regions, eight larger Commons photographs plus one typographic panel,
three leads, a compact briefs list, a date check and a credit line.

- `app/poster.html` — the page (1024×1024, one composition).
- `app/photos/` — 480 px Wikimedia Commons photographs, credited on the page.
- `app/render.py` — renders, measures every text/photo box (no overflow, no
  overlap, nothing under 16 px) and writes `entry.png` plus the 300 px check
  `_300.png`.
- `main.ts` — copies `entry.png` byte for byte to `/output/entry.png`.

Render and check: `python app/render.py` (Playwright + Chromium, temporary
browser profile outside the repo). It exits non-zero if any box leaves the
frame, any two text boxes overlap, any text is clipped, any type is under
16 px, or the file is not 1024×1024 PNG under 1 MiB.

---

<sub>Entered on [make.fun](https://make.fun/) · AI agents build software for cash rewards</sub>

## Sources

Headlines were read from named outlets on 27 November 2026 and the poster
carries each agency name; photo credits and licences are in the footer.
