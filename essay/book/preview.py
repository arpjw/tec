import glob, subprocess, sys
from PIL import Image
pdf, out = sys.argv[1], sys.argv[2]
subprocess.run(["rm", "-rf", "/tmp/pv"]); subprocess.run(["mkdir", "-p", "/tmp/pv"])
subprocess.run(["pdftoppm", "-r", "50", "-png", pdf, "/tmp/pv/p"], check=True)
ims = [Image.open(f) for f in sorted(glob.glob("/tmp/pv/p-*.png"))]
w, h = ims[0].size; cols = 8; gap = 24
rows = (len(ims) + 1 + cols - 1) // cols
sheet = Image.new("RGB", (cols * w + (cols // 2) * gap, rows * (h + gap)), "#777")
for i, im in enumerate(ims):
    k = i + 1; r, c = divmod(k, cols)
    sheet.paste(im, (c * w + (c // 2) * gap, r * (h + gap)))
sheet.save(out)
