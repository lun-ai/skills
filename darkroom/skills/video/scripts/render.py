"""Render explainer.html to PNG frames with a hand-stepped page clock, so the frames are exact
whatever the machine's speed: performance.now and requestAnimationFrame are replaced before the
page loads, every CSS animation is paused and set to the fake clock, and SVG animation is seeked.

Two modes:
  full     every frame at --fps, for the video
  preview  only the moments given with --at (seconds), for a contact sheet; also reports any
           element that leaves the stage or runs into the progress bar at those moments

Usage: python render.py <explainer.html> <out-dir> [--size 1920x1080] [--fps 30] [--at 7.5,19,41]
"""
import argparse, asyncio, json, pathlib
from playwright.async_api import async_playwright

CLOCK = """
(() => {
  let t = 0, q = [], id = 0;
  performance.now = () => t;
  window.requestAnimationFrame = cb => { q.push(cb); return ++id };
  window.__step = ms => {
    t += ms;
    const run = q; q = [];
    run.forEach(cb => cb(t));
    for (const a of document.getAnimations()) {
      if (a.__born === undefined) { a.__born = t; a.pause() }
      a.currentTime = t - a.__born;
    }
    document.querySelectorAll('svg').forEach(s => { s.pauseAnimations(); s.setCurrentTime(t / 1000) });
  };
})();
"""
CSS = """
html, body { margin:0 !important; padding:0 !important; overflow:hidden !important; background: var(--paper) !important }
.wrap { padding:0 !important; max-width:none !important; display:block !important }
.wrap > :not(.stage) { display:none !important }
.stage, .stage[data-format="square"] { width:100vw !important; height:100vh !important; max-width:none !important;
  aspect-ratio:auto !important; border:0 !important; border-radius:0 !important }
"""
OVERFLOW = """
(() => {
  const stage = document.getElementById('stage').getBoundingClientRect();
  const bar = document.getElementById('prog').getBoundingClientRect();
  const scene = document.querySelector('.scene.active');
  const bad = [];
  scene.querySelectorAll('.label, .h, .sub, .fig, .bars, .point, .claim').forEach(el => {
    const r = el.getBoundingClientRect();
    if (!r.width) return;
    const what = (el.className + ' ' + (el.textContent || '').trim().slice(0, 40)).trim();
    if (r.left < stage.left - 1 || r.right > stage.right + 1 || r.top < stage.top - 1) bad.push('leaves the stage: ' + what);
    else if (r.bottom > bar.top - 4) bad.push('runs into the progress bar: ' + what);
  });
  scene.querySelectorAll('.spot, .ring').forEach(el => {
    const f = el.closest('.fig'); if (!f) return;
    const r = el.getBoundingClientRect(), fr = f.getBoundingClientRect(), pad = fr.width * 0.004;
    if (r.left < fr.left + pad || r.top < fr.top + pad || r.right > fr.right - pad || r.bottom > fr.bottom - pad)
      bad.push('mark touches the figure edge and will be clipped: ' + el.className + ' ' + el.getAttribute('style'));
  });
  scene.querySelectorAll('.fig').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width * r.height < stage.width * stage.height * 0.08) bad.push('figure covers under 8% of the stage: ' + el.querySelector('img').getAttribute('src'));
  });
  scene.querySelectorAll('img').forEach(i => { if (!i.naturalWidth) bad.push('image did not load: ' + i.getAttribute('src')) });
  return bad;
})()
"""

async def launch(p):
    try:
        return await p.chromium.launch(args=["--force-device-scale-factor=1"])
    except Exception:
        found = sorted(pathlib.Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux*/chrome"))
        if not found:
            raise
        return await p.chromium.launch(executable_path=str(found[-1]), args=["--force-device-scale-factor=1"])

async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html"); ap.add_argument("out"); ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--fps", type=int, default=30); ap.add_argument("--at", default="")
    a = ap.parse_args()
    html, out = pathlib.Path(a.html).resolve(), pathlib.Path(a.out)
    w, h = map(int, a.size.split("x"))
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("f*.png"):
        old.unlink()
    async with async_playwright() as p:
        b = await launch(p)
        pg = await b.new_page(viewport={"width": w, "height": h})
        await pg.add_init_script(CLOCK)
        await pg.goto(html.as_uri(), wait_until="networkidle")
        await pg.add_style_tag(content=CSS)
        await pg.evaluate("document.getElementById('stage').dataset.format='" + ("square" if w == h else "wide") + "'")
        await pg.evaluate("document.fonts.ready")
        total = await pg.evaluate("[...document.querySelectorAll('.scene')].reduce((a,s)=>a+ +s.dataset.dur,0)")
        await pg.evaluate("document.querySelector('#prog button').click(); window.__step(0)")
        if a.at:
            step, problems, seen = 100, {}, set()
            want = sorted(float(x) for x in a.at.split(","))
            t = 0
            for k, s in enumerate(want):
                while t + step <= s * 1000:
                    await pg.evaluate(f"window.__step({step})"); t += step
                await pg.screenshot(path=str(out / f"f{k:05d}.png"))
                bad = [x for x in await pg.evaluate(OVERFLOW) if x not in seen]   # report each fault once
                seen.update(bad)
                if bad:
                    problems[f"{s:.1f}s"] = bad
            (out / "problems.json").write_text(json.dumps(problems, indent=1))
            print("preview frames", len(want), "layout problems", sum(len(v) for v in problems.values()))
            for when, bad in problems.items():
                for line in bad:
                    print(f"  {when}: {line}")
        else:
            step = 1000 / a.fps
            n = round(total / step)
            for i in range(n):
                await pg.screenshot(path=str(out / f"f{i:05d}.png"))
                await pg.evaluate(f"window.__step({step})")
            print("frames", n, "total_ms", total)
        await b.close()

asyncio.run(main())
