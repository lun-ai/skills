"""Voice <video-dir>/narration.json with Kokoro and time the scenes to it.

narration.json is a list of strings, one per scene, in scene order. Each string is split into spoken
sentences at . ? ! : ; and at a literal " | " (an extra cue point you place by hand). Writes:
  build/narration.wav   the whole voice track
  build/cues.json       per scene: length in ms and the start time of every spoken sentence
  explainer.html        data-dur (scene length) and data-cues (sentence starts, seconds) on each scene
A word can carry its pronunciation: [ICLR](/ˈaɪklɪɹ/).

Usage: python narrate.py <video-dir> [--voice af_heart] [--speed 1.0]
"""
import argparse, json, os, pathlib, re, shutil, sys

RATE, LEAD, TAIL, GAP = 24000, 0.5, 0.9, 0.18   # seconds of silence: before, after, between sentences
SCENE = re.compile(r'(<section class="scene[^"]*") data-dur="\d+"(?: data-cues="[^"]*")?')

def short_espeak_path():
    """espeak-ng truncates long data paths; give it a copy at a short one when needed."""
    import espeakng_loader
    data = espeakng_loader.get_data_path()
    if len(data) > 120:
        short = pathlib.Path.home() / ".cache/darkroom-video/espeak-ng-data"
        if not short.exists():
            short.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(data, short)
        espeakng_loader.get_data_path = lambda: str(short)

def sentences(line):
    parts = []
    for chunk in line.split("|"):
        parts += [s.strip() for s in re.split(r"(?<=[.?!:;])\s+", chunk.strip()) if s.strip()]
    return parts

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vdir"); ap.add_argument("--voice", default="af_heart"); ap.add_argument("--speed", type=float, default=1.0)
    a = ap.parse_args()
    vdir = pathlib.Path(a.vdir).resolve()
    page = vdir / "explainer.html"
    lines = json.loads((vdir / "narration.json").read_text())
    html = page.read_text()
    n_scenes = len(SCENE.findall(html))
    if n_scenes != len(lines):
        sys.exit(f"{n_scenes} scenes in explainer.html but {len(lines)} lines in narration.json: they must match one to one")

    os.environ.setdefault("VIRTUAL_ENV", sys.prefix)   # lets the voice install a missing language model with uv
    short_espeak_path()
    import numpy as np, soundfile as sf
    from kokoro import KPipeline
    pipe = KPipeline(lang_code=a.voice[0], repo_id="hexgrad/Kokoro-82M")

    track, scenes = [], []
    for line in lines:
        clip, cues, t = [np.zeros(int(LEAD * RATE))], [], LEAD
        for k, s in enumerate(sentences(line)):
            audio = np.concatenate([np.asarray(x) for _, _, x in pipe(s, voice=a.voice, speed=a.speed)])
            if k:
                clip.append(np.zeros(int(GAP * RATE))); t += GAP
            cues.append(round(t, 2)); clip.append(audio); t += len(audio) / RATE
        clip.append(np.zeros(int(TAIL * RATE)))
        clip = np.concatenate(clip)
        track.append(clip)
        scenes.append({"dur_ms": round(len(clip) / RATE * 1000), "cues_s": cues, "sentences": sentences(line)})

    build = vdir / "build"; build.mkdir(exist_ok=True)
    sf.write(build / "narration.wav", np.concatenate(track), RATE)
    (build / "cues.json").write_text(json.dumps({"voice": a.voice, "speed": a.speed, "scenes": scenes}, indent=1, ensure_ascii=False))
    it = iter(scenes)
    def put(m):
        s = next(it)
        return f'{m.group(1)} data-dur="{s["dur_ms"]}" data-cues="{",".join(str(c) for c in s["cues_s"])}"'
    page.write_text(SCENE.sub(put, html))
    total = sum(s["dur_ms"] for s in scenes) / 1000
    for k, s in enumerate(scenes, 1):
        print(f"scene {k:2d}  {s['dur_ms'] / 1000:5.1f}s  cues {s['cues_s']}")
    print(f"total {total:.1f}s, {sum(len(l.split()) for l in lines)} words")

if __name__ == "__main__":
    main()
