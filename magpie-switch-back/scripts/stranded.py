#!/usr/bin/env python3
"""List Claude Code background sessions stopped for want of a gateway, and
print a carry-over brief for one of them.

Read-only: it never writes to a job's state or to a transcript.

  stranded.py                 list the stranded sessions
  stranded.py <id|name>       print a carry-over brief for one session
  stranded.py --all           list every background session with its state
"""

import glob
import json
import os
import sys

CLAUDE_DIR = os.environ.get("CLAUDE_CONFIG_DIR", os.path.expanduser("~/.claude"))
MARK = "No LLM gateway"  # start of the detail Claude Code writes on these jobs
LAST_ASKS = 6  # how many of the user's latest prompts go into the brief
ASK_CHARS = 1200
REPLY_CHARS = 4000


def load_jobs():
    jobs = []
    for path in sorted(glob.glob(os.path.join(CLAUDE_DIR, "jobs", "*", "state.json"))):
        try:
            with open(path) as f:
                state = json.load(f)
        except (OSError, ValueError):
            continue
        state["_short"] = os.path.basename(os.path.dirname(path))
        jobs.append(state)
    return jobs


def is_stranded(job):
    return str(job.get("detail", "")).startswith(MARK)


def transcript_path(job):
    path = job.get("linkScanPath")
    if path and os.path.exists(path):
        return path
    sid = job.get("resumeSessionId") or job.get("sessionId")
    hits = glob.glob(os.path.join(CLAUDE_DIR, "projects", "*", f"{sid}.jsonl"))
    return hits[0] if hits else None


def text_of(content):
    """The plain text of a message's content; '' for tool results."""
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if isinstance(block, dict) and block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "\n".join(parts)


def read_transcript(path):
    asks, last_reply, branch, cwd = [], "", None, None
    with open(path) as f:
        for line in f:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get("isSidechain"):
                continue
            branch = entry.get("gitBranch") or branch
            cwd = entry.get("cwd") or cwd
            message = entry.get("message")
            if not isinstance(message, dict):
                continue
            text = text_of(message.get("content")).strip()
            if not text:
                continue
            if entry.get("type") == "user" and not entry.get("isMeta"):
                if not text.startswith("<"):  # harness notes, not typed by the user
                    asks.append((entry.get("timestamp", "")[:16], text))
            elif entry.get("type") == "assistant" and message.get("model") != "<synthetic>":
                last_reply = text
    return asks, last_reply, branch, cwd


def clip(text, limit):
    return text if len(text) <= limit else text[:limit] + f" […{len(text) - limit} more characters]"


def brief(job):
    path = transcript_path(job)
    out = [f"# Carry-over brief: {job.get('name') or job['_short']}", ""]
    out.append(f"- Old session: `{job.get('sessionId')}` (job `{job['_short']}`), stopped {job.get('updatedAt', '?')}")
    out.append(f"- Folder: `{job.get('cwd')}`")
    out.append(f"- Transcript: `{path}`")
    asks, last_reply, branch, last_cwd = read_transcript(path) if path else ([], "", None, None)
    if branch:
        out.append(f"- Git branch the transcript last recorded (can lag; check with git): `{branch}`")
    if last_cwd and last_cwd != job.get("cwd"):
        out.append(f"- Working folder at the end: `{last_cwd}`")
    out += ["", "## What the session was started for", "", clip(str(job.get("intent", "")), ASK_CHARS)]
    if asks:
        out += ["", f"## The user's last {min(LAST_ASKS, len(asks))} prompts (oldest first)", ""]
        for when, text in asks[-LAST_ASKS:]:
            out.append(f"- {when}: {clip(text, ASK_CHARS)}")
    if last_reply:
        out += ["", "## The session's last message", "", clip(last_reply, REPLY_CHARS)]
    ask = (job.get("needsAsk") or {}).get("text")
    if ask:
        out += ["", "## What it was waiting on", "", ask]
        if job.get("suggestedReply"):
            out.append(f"\nSuggested reply at the time: {job['suggestedReply']}")
    children = job.get("children") or []
    if children:
        out += ["", "## Artifacts it published", ""]
        seen = set()
        for child in children:
            if child.get("href") and child["href"] not in seen:
                seen.add(child["href"])
                out.append(f"- {child.get('title', '')}: {child['href']}")
    return "\n".join(out)


def main(argv):
    jobs = load_jobs()
    if len(argv) > 1 and argv[1] not in ("--all",):
        want = argv[1]
        hits = [j for j in jobs if want in (j["_short"], j.get("sessionId"), j.get("name"))]
        if not hits:
            hits = [j for j in jobs if want.lower() in str(j.get("name", "")).lower()]
        if len(hits) != 1:
            print(f"{len(hits)} sessions match {want!r}; give the job id.", file=sys.stderr)
            for j in hits:
                print(f"  {j['_short']}  {j.get('name')}", file=sys.stderr)
            return 1
        print(brief(hits[0]))
        return 0
    rows = jobs if len(argv) > 1 else [j for j in jobs if is_stranded(j)]
    if not rows:
        print("No session is stopped for want of a gateway.")
        return 0
    for j in rows:
        mark = "stranded" if is_stranded(j) else str(j.get("state"))
        print(f"{j['_short']}  {mark:9}  {str(j.get('updatedAt', ''))[:16]}  {j.get('name')}  ({j.get('cwd')})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
