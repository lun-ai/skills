#!/usr/bin/env bash
# Create the one environment every darkroom:video script runs in. Safe to re-run.
# It lives at a short path on purpose: espeak-ng (used by the voice) fails on long data paths.
set -euo pipefail
ENV="${DARKROOM_VIDEO_ENV:-$HOME/.cache/darkroom-video/venv}"
PY="$ENV/bin/python"
[ -x "$PY" ] || uv venv --python 3.11 "$ENV"
# torch first and pinned: the voice's dependencies break on recent torch, and the CPU build is enough.
uv pip install -q --python "$PY" "torch==2.6.0" --index-url https://download.pytorch.org/whl/cpu
uv pip install -q --python "$PY" "kokoro>=0.9.4" "misaki[en]" soundfile numpy playwright imageio-ffmpeg pymupdf pillow
# the English model the voice would otherwise try to download with pip, which a uv environment lacks
"$PY" -c "import en_core_web_sm" 2>/dev/null || uv pip install -q --python "$PY" \
  "https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
"$PY" -m playwright install chromium >/dev/null 2>&1 || echo "note: could not download Chromium; render.py will look for one already in ~/.cache/ms-playwright"
"$PY" - <<'PYEOF'
import importlib.metadata as m, imageio_ffmpeg
print("darkroom-video env ready:", ", ".join(f"{p} {m.version(p)}" for p in ("torch", "kokoro", "playwright", "pymupdf")))
print("ffmpeg:", imageio_ffmpeg.get_ffmpeg_exe())
PYEOF
echo "python: $PY"
