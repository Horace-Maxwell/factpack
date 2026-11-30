"""Crop transparent margins (keeping 8px) so README images scale as large as possible."""
import sys

from PIL import Image

for path in sys.argv[1:]:
    im = Image.open(path)
    box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if box:
        pad = 16  # @2x pixels
        l, t, r, b = box
        im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, b + pad))).save(path, optimize=True)
