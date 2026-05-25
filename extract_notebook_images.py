"""Extract all image outputs from Breast_Cancer.ipynb into PNG files."""
import json, base64, os

with open("Breast_Cancer.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

os.makedirs("notebook_plots", exist_ok=True)

img_count = 0
for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] != "code":
        continue
    for out in cell.get("outputs", []):
        if "data" in out and "image/png" in out["data"]:
            img_count += 1
            img_data = out["data"]["image/png"]
            if isinstance(img_data, list):
                img_data = "".join(img_data)
            png_bytes = base64.b64decode(img_data)
            # Try to get a name from the source code (savefig)
            src = "".join(cell.get("source", []))
            name = None
            if "savefig(" in src:
                start = src.index("savefig(") + len("savefig(")
                quote = src[start]
                end = src.index(quote, start + 1)
                name = src[start + 1:end].replace(".png", "")
            if name is None:
                name = f"plot_{img_count:02d}"
            fpath = f"notebook_plots/{name}.png"
            with open(fpath, "wb") as imgf:
                imgf.write(png_bytes)
            print(f"  [{img_count:2d}] Cell {i+1:2d} -> {fpath} ({len(png_bytes)} bytes)")

print(f"\nExtracted {img_count} images to notebook_plots/")
