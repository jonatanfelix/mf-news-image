# Layout audit: reports geometry that would clip or overflow in the 1024px poster.
from playwright.sync_api import sync_playwright
from pathlib import Path
import json

url = (Path(__file__).parent / "poster.html").resolve().as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    pg = b.new_page(viewport={"width": 1024, "height": 1024}, device_scale_factor=1)
    pg.goto(url)
    pg.evaluate("document.fonts.ready")
    data = pg.evaluate("""() => {
      const r = el => { const b = el.getBoundingClientRect();
        return {x:+b.x.toFixed(1), y:+b.y.toFixed(1), w:+b.width.toFixed(1), h:+b.height.toFixed(1),
                right:+b.right.toFixed(1), bottom:+b.bottom.toFixed(1)}; };
      const h1 = document.querySelector('h1');
      const out = {h1: r(h1), h1Font: getComputedStyle(h1).fontFamily,
                   h1Size: getComputedStyle(h1).fontSize,
                   body: {sw: document.body.scrollWidth, sh: document.body.scrollHeight},
                   cards: []};
      document.querySelectorAll('.card').forEach(c => {
        const h2 = c.querySelector('h2'), chip = c.querySelector('.chip');
        const cb = c.getBoundingClientRect(), hb = h2.getBoundingClientRect();
        out.cards.push({label: h2.innerText.replace(/\\n/g,' '), card: r(c), h2: r(h2), chip: r(chip),
                        lines: Math.round(hb.height / parseFloat(getComputedStyle(h2).lineHeight)),
                        font: getComputedStyle(h2).fontSize,
                        bottomSlack: +(cb.bottom - hb.bottom).toFixed(1),
                        rightSlack: +(cb.right - hb.right).toFixed(1)});
      });
      return out;
    }""")
    print(json.dumps(data, indent=1))
    b.close()
