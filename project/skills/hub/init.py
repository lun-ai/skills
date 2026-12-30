"""Install the results hub in a project: python init.py <project folder>

Copies the kit to <project>/hub. Run it again to update hub.py and reader.py; files the project
owns (register, definitions, decisions, approvals, runs) are never overwritten.
"""
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent / "kit"
SETUP = Path(__file__).resolve().parent.parent / "experiments" / "templates" / "setup.md"
TOOL = {"hub.py", "reader.py"}


def main(project: str) -> None:
    root = Path(project).resolve()
    if not root.is_dir():
        sys.exit(f"no such folder: {root}")
    hub = root / "hub"
    for d in ("runs", "experiments", "build"):
        (hub / d).mkdir(parents=True, exist_ok=True)
    for src in [*sorted(p for p in KIT.iterdir() if p.is_file()), SETUP]:
        name = {"gitignore": ".gitignore", "setup.md": "setup_template.md"}.get(src.name, src.name)
        dst = hub / name
        if dst.exists() and name not in TOOL:
            print(f"kept    hub/{name}")
            continue
        print(f"{'updated' if dst.exists() else 'wrote  '} hub/{name}")
        shutil.copyfile(src, dst)


if __name__ == "__main__":
    main(sys.argv[1]) if len(sys.argv) == 2 else sys.exit(__doc__)
