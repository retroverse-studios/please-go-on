"""The real title screen, put on the monitor in the box painting.

    python3 tools/box_screen.py         (after make shots; writes art/boxart-screen.jpg)

assets/title.png is cropped to its picture and set in the painted screen of
art/boxart.jpg, in its own colours, with a soft glow and rounded corners.
"""
import os
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLASS = (343, 569, 551, 767)    # the painted screen
MARGIN = 26                     # the glass left bare at each side of the words
BLACK = (9, 16, 18)             # an unlit tube, in this room's light


def main():
    art = Image.open(os.path.join(ROOT, "art", "boxart.jpg")).convert("RGB")
    title = Image.open(os.path.join(ROOT, "assets", "title.png")).convert("RGB")
    title = title.crop(title.convert("L").point(lambda v: 255 if v > 40 else 0).getbbox())
    w, h = GLASS[2] - GLASS[0], GLASS[3] - GLASS[1]
    tw = w - 2 * MARGIN
    th = round(title.height * tw / title.width)
    big = Image.new("RGB", (w * 4, h * 4))
    big.paste(title.resize((tw * 4, th * 4), Image.LANCZOS), (MARGIN * 4, (h - th) * 2))
    words = ImageEnhance.Brightness(big.resize((w, h), Image.LANCZOS)).enhance(1.2)
    glow = ImageEnhance.Brightness(words.filter(ImageFilter.GaussianBlur(4))).enhance(0.8)
    glass = ImageChops.screen(Image.new("RGB", (w, h), BLACK), ImageChops.screen(words, glow))
    mask = Image.new("L", (w * 4, h * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), radius=72, fill=255)
    art.paste(glass, GLASS[:2], mask.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)))
    art.save(os.path.join(ROOT, "art", "boxart-screen.jpg"), quality=92, optimize=True)


if __name__ == "__main__":
    main()
