from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True)
    pg=b.new_page(viewport={"width":1024,"height":1024})
    pg.goto((Path("app/poster.html").resolve()).as_uri())
    pg.evaluate("document.fonts.ready")
    print(pg.evaluate("""() => {
      const tw = el => { const r=document.createRange(); r.selectNodeContents(el); const b=r.getBoundingClientRect(); return {x:+b.x.toFixed(1),w:+b.width.toFixed(1),right:+b.right.toFixed(1)}; };
      const h1=document.querySelector('h1'), strap=document.querySelector('.strap b');
      const regions=[...document.querySelectorAll('.region')].map(el=>({text:el.innerText.replace(/\\n/g,' '), box:el.getBoundingClientRect().width, name:el.querySelector('.name').scrollWidth, nameBox:el.querySelector('.name').getBoundingClientRect().width}));
      return {h1:tw(h1), strap:tw(strap), regions};
    }"""))
    b.close()
