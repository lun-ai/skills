"""Turn the paper's figures into the PNGs the scenes use, from <video-dir>/figures.json.

figures.json is a list; each entry makes one PNG in <video-dir>/figs/:
  {"out": "overview",                 name of the PNG (figs/overview.png)
   "source": "../paper/figs/fig1.pdf", PDF, SVG, PNG or JPG; relative to the video folder, or absolute
   "page": 1,                          optional, PDF page (1-based)
   "crop": [0.32, 0.03, 0.56, 0.90],   optional, left top right bottom as fractions of the figure
   "width": 2400}                      optional, target width in pixels
The same source may appear several times with different crops: a whole figure and close-ups of its parts.
Every PNG also gets a proof, build/proofs/<out>_grid.png, with a line every 10% of its width and height:
read crop fractions and spotlight positions off the proof instead of guessing them.

Usage: python extract_figures.py <video-dir>
"""
import json, pathlib, sys
import pymupdf
from PIL import Image, ImageDraw

def proof(png, dest):
    im = Image.open(png).convert("RGB"); im.thumbnail((1600, 1600)); d = ImageDraw.Draw(im)
    for k in range(1, 10):
        x, y = im.width * k // 10, im.height * k // 10
        d.line([x, 0, x, im.height], fill="#d04a8c", width=1); d.text((x + 3, 3), f"{k * 10}%", fill="#d04a8c")
        d.line([0, y, im.width, y], fill="#d04a8c", width=1); d.text((3, y + 3), f"{k * 10}%", fill="#d04a8c")
    im.save(dest)

def main(vdir):
    vdir = pathlib.Path(vdir).resolve()
    out_dir = vdir / "figs"; out_dir.mkdir(parents=True, exist_ok=True)
    proofs = vdir / "build" / "proofs"; proofs.mkdir(parents=True, exist_ok=True)
    done = []
    for e in json.loads((vdir / "figures.json").read_text()):
        src = (vdir / e["source"]).resolve()
        if not src.exists():
            sys.exit(f"figure source not found: {src}")
        page = pymupdf.open(src)[e.get("page", 1) - 1]
        r = page.rect
        l, t, rr, b = e.get("crop", [0, 0, 1, 1])
        clip = pymupdf.Rect(r.x0 + l * r.width, r.y0 + t * r.height, r.x0 + rr * r.width, r.y0 + b * r.height)
        zoom = min(e.get("width", 2400) / clip.width, 12)
        pm = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, alpha=False)
        dest = out_dir / f"{e['out']}.png"
        pm.save(dest)
        proof(dest, proofs / f"{e['out']}_grid.png")
        done.append({**e, "png": f"figs/{dest.name}", "pixels": [pm.width, pm.height]})
        print(f"{dest.name}  {pm.width}x{pm.height}  aspect {pm.width / pm.height:.2f}  from {src.name}")
    return done

if __name__ == "__main__":
    main(sys.argv[1])
