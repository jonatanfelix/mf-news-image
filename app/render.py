# Renders poster.html at 1024x1024, measures every text/photograph box, writes
# entry.png, _300.png and a JSON report. Fails on overflow or text overlap.
import json
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
ROOT = HERE.parent
W = H = 1024

JS = r"""
() => {
  const out = { boxes: [], overflow: [], doc: {} };
  const isTextLeaf = el => {
    if (!el.childNodes.length) return false;
    let has = false;
    for (const n of el.childNodes) {
      if (n.nodeType === 3 && n.textContent.trim()) has = true;
      if (n.nodeType === 1) return false;
    }
    return has;
  };
  const name = el => el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ').join('.') : '');
  document.querySelectorAll('body *').forEach(el => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return;
    const r = el.getBoundingClientRect();
    let text = '';
    if (isTextLeaf(el)) text = el.textContent.replace(/\s+/g, ' ').trim().slice(0, 80);
    const dsp = cs.display;
    out.boxes.push({
      name: name(el), text, display: dsp,
      x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1),
      right: +r.right.toFixed(1), bottom: +r.bottom.toFixed(1),
      font: parseFloat(cs.fontSize),
      leaf: !!text,
      img: el.tagName === 'IMG',
    });
    if (cs.overflow === 'hidden' && (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1)) {
      out.overflow.push({ name: name(el), text: el.textContent.replace(/\s+/g, ' ').trim().slice(0, 70),
        sw: el.scrollWidth, cw: el.clientWidth, sh: el.scrollHeight, ch: el.clientHeight });
    }
    if (cs.overflow !== 'hidden' && (el.scrollWidth > el.clientWidth + 1)) {
      out.spill = out.spill || [];
      out.spill.push({ name: name(el), text: el.textContent.replace(/\s+/g, ' ').trim().slice(0, 70),
        sw: el.scrollWidth, cw: el.clientWidth });
    }
  });
  out.doc = { sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight,
              bw: document.body.scrollWidth, bh: document.body.scrollHeight };
  out.sections = {};
  document.querySelectorAll('header,.leadband,.leads,.grid,.card,.lower,.alsohead,.alsocols,.mapbox,.datecheck,footer,.sidebar').forEach((el, i) => {
    if (!el.getBoundingClientRect().height) return;
    if (el.classList.contains('card') && i > 0) return;
    const r = el.getBoundingClientRect();
    out.sections[i + ':' + el.tagName.toLowerCase() + '.' + el.className] =
      [+r.x.toFixed(1), +r.y.toFixed(1), +r.right.toFixed(1), +r.bottom.toFixed(1)];
  });
  return out;
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
    pg.goto((HERE / "poster.html").resolve().as_uri())
    pg.wait_for_timeout(350)
    pg.evaluate("document.fonts.ready")
    data = pg.evaluate(JS)
    pg.screenshot(path=str(ROOT / "entry.png"), type="png")
    b.close()

issues = []
if data["doc"]["sw"] > W or data["doc"]["sh"] > H:
    issues.append(f"document size {data['doc']} exceeds {W}x{H}")

frame = []
for bx in data["boxes"]:
    if bx["x"] < -0.5 or bx["y"] < -0.5 or bx["right"] > W + 0.5 or bx["bottom"] > H + 0.5:
        frame.append(bx)
if frame:
    issues.append("outside frame: " + ", ".join(f"{b['name']}({b['x']},{b['y']},{b['right']},{b['bottom']})" for b in frame[:8]))

leaves = [b for b in data["boxes"] if b["leaf"] and b["display"] not in ("inline", "inline-block") and b["w"] > 0 and b["h"] > 0]
overlaps = []
for i, a in enumerate(leaves):
    for c in leaves[i + 1:]:
        ox = min(a["right"], c["right"]) - max(a["x"], c["x"])
        oy = min(a["bottom"], c["bottom"]) - max(a["y"], c["y"])
        if ox > 1 and oy > 1:
            overlaps.append((a["name"], a["text"][:32], c["name"], c["text"][:32], round(ox, 1), round(oy, 1)))
if overlaps:
    issues.append(f"{len(overlaps)} text overlaps")

small = [b for b in leaves if b["font"] < 16]
if small:
    issues.append("type under 16px: " + ", ".join(f"{b['name']}({b['font']}px, {b['text'][:24]})" for b in small[:8]))

if data["overflow"]:
    issues.append(f"{len(data['overflow'])} clipped text boxes")
if data.get("spill"):
    issues.append(f"{len(data['spill'])} horizontal spills")

size = (ROOT / "entry.png").stat().st_size
im = Image.open(ROOT / "entry.png")
if im.size != (W, H):
    issues.append(f"wrong size {im.size}")
im.resize((300, 300), Image.LANCZOS).save(ROOT / "_300.png", optimize=True)

report = {
    "bytes": size,
    "size": im.size,
    "doc": data["doc"],
    "text_boxes": len(leaves),
    "sections": data.get("sections", {}),
    "issues": issues,
    "overlaps": overlaps[:20],
    "overflow": data["overflow"][:20],
    "spill": data.get("spill", [])[:20],
    "outside": [{"name": b["name"], "rect": [b["x"], b["y"], b["right"], b["bottom"]], "text": b["text"][:40]} for b in frame[:10]],
}
(ROOT / "app" / "measure.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print(json.dumps(report, indent=1))
sys.exit(1 if issues else 0)
