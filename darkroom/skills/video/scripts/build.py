"""Build a darkroom video from its folder, and record every intermediate in manifest.json.

  python build.py <video-dir> --preview      figures + voice + a contact sheet of every scene (fast; do this first)
  python build.py <video-dir>                the same, then every frame and the narrated MP4
Options: --size 1920x1080 (or 1080x1080), --fps 30, --voice af_heart, --speed 1.0,
         --keep-voice (reuse build/narration.wav when narration.json has not changed since it was made)

Run it with the environment's python (see setup_env.sh). The video is <video-dir>/<folder-name>_<ratio>.mp4.
"""
import argparse, datetime, hashlib, importlib.metadata as md, json, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent

def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()[:16]

def run(*cmd):
    print("+", pathlib.Path(str(cmd[1])).name if str(cmd[1]).endswith(".py") else "ffmpeg", flush=True)
    subprocess.run([str(c) for c in cmd], check=True)

def scene_times(html):
    """(start, length, cues) in seconds for every scene, read from data-dur / data-cues."""
    out, t = [], 0.0
    for m in re.finditer(r'<section class="scene[^"]*" data-dur="(\d+)"(?: data-cues="([^"]*)")?', html):
        d = int(m.group(1)) / 1000
        cues = [float(c) for c in (m.group(2) or "").split(",") if c]
        out.append((t, d, cues)); t += d
    return out

def sheet(frames_dir, labels, dest, cols=2, cell=(960, 540), per=8):
    from PIL import Image, ImageDraw
    files = sorted(frames_dir.glob("f*.png"))
    first = Image.open(files[0]); cell = (cell[0], round(cell[0] * first.height / first.width))
    made = []
    for s in range(0, len(files), per):
        part = files[s:s + per]
        rows = -(-len(part) // cols)
        im = Image.new("RGB", (cols * cell[0], rows * cell[1]), "white")
        d = ImageDraw.Draw(im)
        for k, f in enumerate(part):
            x, y = (k % cols) * cell[0], (k // cols) * cell[1]
            im.paste(Image.open(f).resize(cell, Image.LANCZOS), (x, y))
            d.rectangle([x, y, x + cell[0] - 1, y + cell[1] - 1], outline="#bbbbbb")
            d.text((x + 8, y + 6), f"{labels[s + k]}   {f.name}", fill="#a9502c")
        p = dest.with_name(f"{dest.stem}_{s // per + 1}.png"); im.save(p); made.append(p)
    return made

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vdir"); ap.add_argument("--preview", action="store_true")
    ap.add_argument("--size", default="1920x1080"); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--voice", default="af_heart"); ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--keep-voice", action="store_true")
    a = ap.parse_args()
    vdir = pathlib.Path(a.vdir).resolve(); build = vdir / "build"; build.mkdir(exist_ok=True)
    page, narr, manifest_path = vdir / "explainer.html", vdir / "narration.json", vdir / "manifest.json"
    for need in (page, narr):
        if not need.exists():
            sys.exit(f"missing {need.name} in {vdir}")
    man = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    py = sys.executable

    # 1 figures
    figures = []
    if (vdir / "figures.json").exists():
        sys.path.insert(0, str(HERE)); import extract_figures
        figures = extract_figures.main(vdir)
        for f in figures:
            f["source_sha256"] = sha((vdir / f["source"]).resolve())
    for src in re.findall(r'<img[^>]+src="([^"]+)"', page.read_text()):
        if not (vdir / src).exists():
            sys.exit(f"explainer.html shows {src}, which does not exist")

    # 2 voice
    voice_key = f"{sha(narr)}:{a.voice}:{a.speed}"
    if a.keep_voice and (build / "narration.wav").exists() and man.get("voice", {}).get("key") == voice_key:
        print("voice unchanged, kept")
    else:
        run(py, HERE / "narrate.py", vdir, "--voice", a.voice, "--speed", a.speed)
    cues = json.loads((build / "cues.json").read_text())
    times = scene_times(page.read_text())
    total = sum(d for _, d, _ in times)

    # 3 contact sheet: a moment after every spoken sentence starts (the first included), and the end of every scene
    at, labels = [], []
    for k, (t0, d, cs) in enumerate(times, 1):
        moments = sorted({round(min(c + 1.2, d - 0.6), 1) for c in cs} | {round(d - 0.6, 1)})
        for m in moments:
            at.append(round(t0 + m, 1)); labels.append(f"scene {k}  +{m:.1f}s")
    for old in build.glob("contact_sheet_*.png"):
        old.unlink()
    prev = build / "preview"
    run(py, HERE / "render.py", page, prev, "--size", a.size, "--at", ",".join(str(x) for x in at))
    sheets = sheet(prev, labels, build / "contact_sheet.png")
    problems = json.loads((prev / "problems.json").read_text())

    man.update({
        "updated": datetime.datetime.now().isoformat(timespec="seconds"),
        "sources": {"storyboard": "storyboard.md" if (vdir / "storyboard.md").exists() else None,
                    "narration": "narration.json", "page": "explainer.html", "figures_spec": "figures.json" if figures else None},
        "figures": figures,
        "voice": {"key": voice_key, "engine": "kokoro " + md.version("kokoro"), "voice": a.voice, "speed": a.speed,
                  "audio": "build/narration.wav", "cues": "build/cues.json"},
        "scenes": [{"n": k, "start_s": round(t0, 2), "length_s": round(d, 2), "narration": line}
                   for k, ((t0, d, _), line) in enumerate(zip(times, json.loads(narr.read_text())), 1)],
        "length_s": round(total, 1),
        "preview": {"frames": "build/preview/", "contact_sheets": [str(s.relative_to(vdir)) for s in sheets], "layout_problems": problems},
        "tools": {p: md.version(p) for p in ("playwright", "torch", "pymupdf", "imageio-ffmpeg")},
    })

    # 4 frames and video
    if not a.preview:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        w, h = map(int, a.size.split("x"))
        ratio = "1x1" if w == h else "16x9" if abs(w / h - 16 / 9) < .01 else f"{w}x{h}"
        video = vdir / f"{vdir.name}_{ratio}.mp4"
        frames = build / f"frames_{ratio}"
        run(py, HERE / "render.py", page, frames, "--size", a.size, "--fps", a.fps)
        run(ff, "-y", "-loglevel", "error", "-framerate", a.fps, "-i", frames / "f%05d.png", "-i", build / "narration.wav",
            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
            "-shortest", "-movflags", "+faststart", video)
        man.setdefault("videos", {})[ratio] = {
            "file": video.name, "size": a.size, "fps": a.fps, "bytes": video.stat().st_size, "sha256": sha(video),
            "frames": str(frames.relative_to(vdir)) + "/", "frame_count": len(list(frames.glob("f*.png"))),
            "page_sha256": sha(page), "narration_sha256": sha(narr), "built": man["updated"]}
        print(f"video: {video}  ({video.stat().st_size / 1e6:.1f} MB, {total:.1f}s)")

    manifest_path.write_text(json.dumps(man, indent=1, ensure_ascii=False))
    print(f"length {total:.1f}s over {len(times)} scenes; contact sheets: {', '.join(str(s) for s in sheets)}")
    if problems:
        print("LAYOUT PROBLEMS to fix before the full build:")
        for when, bad in problems.items():
            for line in bad:
                print(f"  {when}: {line}")
    print(f"manifest: {manifest_path}")

if __name__ == "__main__":
    main()
