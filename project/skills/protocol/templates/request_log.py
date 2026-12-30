"""Per-call record of the parameters actually sent to a model (protocol evidence).

When PROTOCOL_REQUEST_LOG names a file, each call appends one JSON line: role, model, the
fields in FIELDS as passed to the provider call (`<absent>` when a field was not sent), and the
names of the registered prompt markers the request contained. The prompt itself is never
written. The smoke-verifier subagent reads these files when it fills in a protocol report.
Without the variable nothing is written.

Use: call log_request() immediately before every provider call, with the exact kwargs passed.

    from request_log import log_request, register_markers
    register_markers({"label_definitions": "SUPPORT means the evidence"})   # once, at import
    log_request("main_agent", model, kwargs)
    response = client.create(**kwargs)

Code that runs in another environment (a vendored baseline) should import this module inside
try/except and fall back to a no-op, so that logging can never break a run.
"""

from __future__ import annotations

import json
import os
import threading
import time

ENV = "PROTOCOL_REQUEST_LOG"
# Request fields recorded per call. Edit for the provider API in use.
FIELDS = (
    "temperature",
    "top_p",
    "max_tokens",
    "seed",
    "thinking",
    "reasoning_effort",
    "extra_body",
)
# kwargs that carry prompt text, searched for markers.
PROMPT_KEYS = ("messages", "input", "instructions", "system", "prompt")

_LOCK = threading.Lock()
_MARKERS: dict[str, str] = {}


def register_markers(markers: dict[str, str]) -> None:
    """name -> a short, distinctive fragment of prompt text. A report axis such as
    `label_definitions_in_prompt` is then evidenced by the marker name appearing in
    `prompt_markers` on every call that should carry it."""
    _MARKERS.update(markers)


def log_request(
    role: str,
    model: str,
    kwargs: dict,
    path: str | None = None,
    prompt_text: str | None = None,
    extra: dict | None = None,
) -> None:
    path = path or os.environ.get(ENV)
    if not path:
        return
    row = {"ts": round(time.time(), 3), "pid": os.getpid(), "role": role, "model": model}
    for k in FIELDS:
        row[k] = kwargs[k] if k in kwargs else "<absent>"
    text = prompt_text
    if text is None and any(k in kwargs for k in PROMPT_KEYS):
        text = json.dumps([kwargs.get(k) for k in PROMPT_KEYS], default=str)
    if text is not None and _MARKERS:
        # a fragment may appear raw, or JSON-escaped inside serialised messages
        row["prompt_markers"] = sorted(
            k for k, frag in _MARKERS.items() if frag in text or json.dumps(frag)[1:-1] in text
        )
    if extra:
        row.update(extra)
    try:
        with _LOCK, open(path, "a") as fh:
            fh.write(json.dumps(row, default=str) + "\n")
    except OSError:
        pass  # evidence logging must never break a run
