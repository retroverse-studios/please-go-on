"""The date spinning, as a GIF, from the real cartridge.

    python3 tools/spin_gif.py           (after make; writes downloads/date-spin.gif)

Two trips from the shelf: back to 1871 for The Dark Light, then along the
shelf and forward to 2190 for Signs of Life, each ending on the book's
opening. The sessions are planned in the lab kit's 6507 model and drawn by
the atari-2600 checker, as tools/shots.py does; this takes every third frame
between two marks instead of single shots.
"""
import os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shots  # noqa: E402

EVERY = 3                       # frames: 60 a second to 20
OUT = os.path.join(shots.ROOT, "downloads", "date-spin.gif")
HOLD = 150                      # frames to stay on the opening

PRESS = ("press", "", True, False)
RIGHT = ("press", "R", False, False)
BACK = [
    ("screen", shots.S_TITLE), PRESS, ("screen", shots.S_SHELF),
    ("shot", "a"), ("frames", 45),
    PRESS, ("screen", shots.S_OPEN), ("frames", HOLD),
    ("shot", "b"),
]
FORWARD = [
    ("screen", shots.S_TITLE), PRESS, ("screen", shots.S_SHELF),
    ("shot", "a"), ("frames", 30),
    RIGHT, ("wait",), RIGHT, ("wait",), RIGHT, ("wait",), ("frames", 20),
    PRESS, ("screen", shots.S_OPEN), ("frames", HOLD),
    ("shot", "b"),
]


def record(steps):
    taps, marks, frames, _ = shots.plan(steps)
    every = {f"f{f}": f for f in range(marks["a"], marks["b"] + 1, EVERY)}
    pics = shots.run_rom(taps, every, frames)
    return [pics[k] for k in sorted(pics, key=lambda k: every[k])]


def main():
    frames = record(BACK) + record(FORWARD)
    small = [im.quantize(colors=16, method=Image.Quantize.MEDIANCUT) for im in frames]
    small[0].save(OUT, save_all=True, append_images=small[1:], duration=EVERY * 1000 // 60,
                  loop=0, optimize=True, disposal=1)
    print(f"spin_gif: {len(small)} frames, {os.path.getsize(OUT) // 1024}K, {OUT}")


if __name__ == "__main__":
    main()
