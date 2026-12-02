"""The things to print: a poster, the box and a cartridge label.

    python3 tools/print_art.py            (after make; writes downloads/)
    python3 tools/print_art.py --pages    (only lay out the pages again)

Each is a page of HTML in build/print/, set in the landing page's type and
bands, and turned into a PDF to print and a PNG to look at by headless
Chrome. The screens on them are the real cartridge's: each book's opening is
played to in the lab kit's 6507 model and drawn by the atari-2600 checker,
as tools/shots.py does. The painting is art/boxart-screen.jpg (art/README.md).

Needs Google Chrome ($CHROME), and Node with the checker for the screens.
Fonts come from Google Fonts, so Chrome needs the network.
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shots  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = shots.ROOT
OUT = os.path.join(ROOT, "build", "print")
DOWN = os.path.join(ROOT, "downloads")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

# The four books: (folder, year, title, place, colour as the emulator draws it, a line)
BOOKS = [
    ("dark-light", 1871, "The Dark Light", "Gannet Rock", "#d2a44a",
     "The lamp went dark for an hour. The keeper swears it never went out."),
    ("one-passenger-short", 1909, "One Passenger Short", "Port Ashby", "#75b5ef",
     "212 came aboard. 211 walked off. Nobody remembers the last name on the list."),
    ("night-operator", 1966, "The Night Operator", "The computing annexe", "#d6d6d6",
     "Someone's private talk with the therapist program is pinned to the noticeboard."),
    ("signs-of-life", 2190, "Signs of Life", "The ship", "#75cceb",
     "You wake from a long sleep. Nobody speaks as you do now. Only the signs are left."),
]
GREEN = "#5cba5c"   # the library's colour on the cartridge


def big(im, name):
    """A screen four times over, dot for dot, so a PDF viewer cannot blur it."""
    im.resize((im.width * 4, im.height * 4), Image.NEAREST).save(os.path.join(OUT, name))


def openings():
    """The real opening screen of each book, as build/print/open-N.png."""
    press, right = ("press", "", True, False), ("press", "R", False, False)
    for i in range(len(BOOKS)):
        steps = ([("screen", shots.S_TITLE), press, ("screen", shots.S_SHELF)]
                 + [right, ("wait",)] * i
                 + [press, ("screen", shots.S_OPEN), ("shot", "open")])
        taps, marks, frames, _ = shots.plan(steps)
        big(shots.run_rom(taps, marks, frames)["open"], f"open-{i}.png")
        print(f"print_art: the opening of {BOOKS[i][2]}")


HEAD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow:wght@400;600;700&family=Barlow+Condensed:wght@600;700&family=VT323&display=swap" rel="stylesheet">
<style>
:root {{ --ink: #07090f; --panel: #121a2c; --line: #263149; --paper: #efe6d2; --dim: #a39d8f;
  --brick: #8a2a1e; --red: #c8362f; --orange: #e0702e; --amber: #f0a830; --yellow: #f6d96b; --green: """ + GREEN + """;
  --display: "Anton", Impact, sans-serif; --cond: "Barlow Condensed", "Arial Narrow", sans-serif;
  --body: "Barlow", system-ui, sans-serif; --term: "VT323", monospace; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ background: var(--ink); color: var(--paper); font-family: var(--body);
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
@page {{ size: {w}in {h}in; margin: 0; }}
.page {{ width: {w}in; height: {h}in; position: relative; overflow: hidden; break-after: page; }}
.page:last-child {{ break-after: auto; }}
html[data-only] .page {{ display: none; }}
html[data-only="a"] .page:nth-of-type(1), html[data-only="b"] .page:nth-of-type(2) {{ display: block; }}
.bands {{ background: linear-gradient(var(--brick) 0 20%, var(--red) 0 40%, var(--orange) 0 60%, var(--amber) 0 80%, var(--yellow) 0); }}
.pix {{ image-rendering: pixelated; display: block; background: #000; }}
h1, h2, h3 {{ font-family: var(--display); font-weight: 400; text-transform: uppercase; line-height: .9; }}
.over {{ font: 700 1em/1 var(--cond); letter-spacing: .3em; text-transform: uppercase; }}
{css}
</style>
<script>if (location.hash) document.documentElement.dataset.only = location.hash.slice(1);</script>
</head><body>
"""


def page(name, title, w, h, css, body):
    with open(os.path.join(OUT, name + ".html"), "w") as f:
        f.write(HEAD.format(title=title, w=w, h=h, css=css) + body + "\n</body></html>\n")


# ---- the poster, 18 by 24 inches ------------------------------------------

POSTER_CSS = """
.page { padding: 0; font-size: 22px; }
.top { height: .5in; } .bottom { position: absolute; left: 0; right: 0; bottom: 0; height: .5in; }
.head { padding: .55in .9in 0; }
.head .over { color: var(--amber); font-size: 26px; }
.head h1 { font-size: 270px; margin-top: .2in; letter-spacing: .005em; }
.head h1 span { color: var(--amber); }
.head .shout { font: 700 46px/1.1 var(--cond); letter-spacing: .05em; text-transform: uppercase; margin-top: .25in; }
.grid { display: grid; grid-template-rows: repeat(4, 3.62in); gap: .28in; padding: .4in .9in 0; }
.book { border-top: 12px solid var(--c); display: grid; grid-template-columns: 4.1in 1fr 3.62in; gap: .4in; align-items: center; padding-top: .1in; }
.book .yr { font: 400 218px/.8 var(--display); color: var(--c); letter-spacing: -.01em; }
.book h2 { font-size: 72px; margin: 0 0 .1in; }
.book .place { font: 700 26px/1 var(--cond); letter-spacing: .28em; text-transform: uppercase; color: var(--c); }
.book p { font: 400 36px/1.3 var(--body); color: var(--paper); margin-top: .2in; }
.book img { width: 3.62in; height: 3.36in; border: 7px solid var(--paper); }
.foot { position: absolute; left: .9in; right: .9in; bottom: .8in; display: flex; justify-content: space-between; align-items: end; gap: .5in; }
.eliza { font: 44px/1.02 var(--term); color: var(--green); text-shadow: 0 0 10px rgba(92,186,92,.5); background: #000; padding: .2in .3in; border: 2px solid var(--line); }
.eliza span { color: #3d7f3d; }
.foot .who { text-align: right; font: 700 30px/1.3 var(--cond); letter-spacing: .12em; text-transform: uppercase; }
.foot .who b { display: block; font: 400 60px/1 var(--display); color: var(--amber); letter-spacing: .02em; text-transform: none; }
"""


def poster():
    books = "".join(f"""
  <div class="book" style="--c:{c}">
    <div class="yr">{y}</div>
    <div><h2>{t}</h2><div class="place">{pl}</div><p>{line}</p></div>
    <img class="pix" src="open-{i}.png" alt="">
  </div>""" for i, (_, y, t, pl, c, line) in enumerate(BOOKS))
    body = f"""<div class="page">
<div class="bands top"></div>
<div class="head">
  <p class="over">Retroverse Studios presents &middot; for the Atari 2600</p>
  <h1>Please <span>go on</span></h1>
  <p class="shout">Four books. Four years. Every word you learn is a clue.</p>
</div>
<div class="grid">{books}
</div>
<div class="foot">
  <div class="eliza"><span>&gt;WHO SAW THE LIGHT</span><br>PLEASE GO ON.</div>
  <div class="who">A detective game you play by talking<b>please-go-on.retroverse.studio</b></div>
</div>
<div class="bands bottom"></div>
</div>"""
    page("poster", "PLEASE GO ON: the poster", 18, 24, POSTER_CSS, body)


# ---- the box, front and back, 5 5/8 by 7 1/2 inches -----------------------

BOX_CSS = """
.page { font-size: 11px; }
.front { background: #000 url(boxart-screen.jpg) center 62% / cover no-repeat; }
.front::before { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, rgba(7,9,15,.96) 0, rgba(7,9,15,.75) 24%, rgba(7,9,15,0) 42%); }
.front .brand { position: absolute; left: .3in; top: .25in; color: var(--paper); font-size: 10px; letter-spacing: .34em; }
.front .title { position: absolute; left: .3in; right: .3in; top: .5in; }
.front h1 { font-size: 92px; line-height: .84; text-shadow: 0 5px 0 #000; }
.front h1 span { color: var(--amber); }
.front .bands { height: .17in; margin: .14in 0 .1in; }
.front .sub { color: var(--amber); font-size: 11px; letter-spacing: .26em; }
.burst { position: absolute; right: .18in; top: 3.1in; width: 1.55in; height: 1.55in; display: grid; place-items: center; text-align: center;
  background: var(--red); color: #fff; font: 400 19px/1 var(--display); text-transform: uppercase; transform: rotate(10deg);
  clip-path: polygon(50% 0%,61% 12%,75% 6%,79% 21%,94% 21%,91% 36%,100% 50%,91% 64%,94% 79%,79% 79%,75% 94%,61% 88%,50% 100%,39% 88%,25% 94%,21% 79%,6% 79%,9% 64%,0% 50%,9% 36%,6% 21%,21% 21%,25% 6%,39% 12%); }
.burst b { display: block; font-size: 38px; color: var(--yellow); font-weight: 400; }
.front .foot { position: absolute; left: 0; right: 0; bottom: 0; background: rgba(7,9,15,.9); padding: .1in .3in .1in;
  display: flex; justify-content: space-between; font: 700 10px/1.2 var(--cond); letter-spacing: .2em; text-transform: uppercase; }
.front .foot + .bands { position: absolute; left: 0; right: 0; bottom: .3in; height: .1in; margin: 0; }
.back { padding: .3in .32in; }
.back .bands.top { position: absolute; left: 0; right: 0; top: 0; height: .14in; }
.back h2 { font-size: 40px; margin-top: .14in; }
.back h2 span { color: var(--amber); }
.back .lede { font-size: 12px; line-height: 1.5; margin: .14in 0 .2in; }
.back .shots { display: grid; grid-template-columns: repeat(3, 1fr); gap: .1in; }
.back .shots img { width: 100%; border: 3px solid var(--paper); }
.back .shots figcaption { font: 700 9px/1.25 var(--cond); letter-spacing: .06em; text-transform: uppercase; color: var(--dim); padding-top: .04in; }
.back .shelf { display: grid; grid-template-columns: 1fr 1fr; gap: .14in .18in; margin: .22in 0 .2in; }
.back .shelf div { border-left: 5px solid var(--c); padding-left: .08in; }
.back .shelf b { font: 400 24px/1 var(--display); color: var(--c); }
.back .shelf i { font: 400 15px/1 var(--display); font-style: normal; text-transform: uppercase; margin-left: .05in; }
.back .shelf p { font-size: 10.5px; line-height: 1.35; color: var(--dim); margin-top: .03in; }
.back .how { font-size: 11px; line-height: 1.45; margin-bottom: .1in; }
.back .how b { color: var(--amber); }
.back .small { position: absolute; left: .32in; right: .32in; bottom: .28in; font-size: 7.5px; line-height: 1.4; color: var(--dim); border-top: 1px solid var(--line); padding-top: .07in; }
.back .small b { color: var(--paper); font: 400 13px/1 var(--display); letter-spacing: .02em; display: block; margin-bottom: .04in; }
"""


def box():
    shelf = "".join(f"""<div style="--c:{c}"><b>{y}</b><i>{t}</i><p>{line}</p></div>"""
                    for _, y, t, _, c, line in BOOKS)
    body = f"""<div class="page front">
  <div class="brand over">Retroverse Studios</div>
  <div class="title">
    <h1>Please<br><span>go on</span></h1>
    <div class="bands"></div>
    <div class="sub over">A detective game you play by talking</div>
  </div>
  <div class="burst"><span><b>4</b>books!<br>12 endings!</span></div>
  <div class="foot"><span>1 player &middot; joystick</span><span>For the Atari 2600</span><span>128K</span></div>
  <div class="bands"></div>
</div>
<div class="page back">
  <div class="bands top"></div>
  <h2>No gun. No magnifying glass. <span>Only words.</span></h2>
  <p class="lede">A shelf of four books, each a case in its own year. Open one and the date spins to it.
  Question the witnesses, who answer the way ELIZA answered in 1966: by keywords, patterns and turning
  your words back on you. Every word you learn is a clue. Say the truth to the right person, and the
  book has its ending. Three endings to each book, and none of them wrong.</p>
  <div class="shots">
    <figure><img class="pix" src="shelf.png" alt=""><figcaption>Choose a book</figcaption></figure>
    <figure><img class="pix" src="reply.png" alt=""><figcaption>Build a sentence, word by word</figcaption></figure>
    <figure><img class="pix" src="signs-reply.png" alt=""><figcaption>In 2190, only signs</figcaption></figure>
  </div>
  <div class="shelf">{shelf}</div>
  <p class="how"><b>How to play.</b> Push the stick to choose a word, press the button to add it, hold the
  button to say it. Some witnesses trust you slowly. Some lie. One speaks only in pictures.</p>
  <p class="how"><b>What you need.</b> An Atari 2600 and a joystick, with the game on a Harmony, UnoCart or
  PlusCart. Or play it in Stella, or in your browser on the game's page. 128K, cartridge type 3E, no extra chips.</p>
  <div class="small"><b>please-go-on.retroverse.studio</b>
  &copy; 2026 Retroverse Studios. ELIZA was written by Joseph Weizenbaum at MIT in 1966; this game is new code
  and new writing, after his paper. The wary witness is after Kenneth Colby's PARRY. All books, places and people
  are invented. Atari 2600 is a trademark of Atari Interactive, Inc. This game is not made or endorsed by Atari.</div>
</div>"""
    page("box", "PLEASE GO ON: the box", 5.625, 7.5, BOX_CSS, body)


# ---- the label: the front, 3.4 by 2.75 inches and an eighth to bleed -----

LABEL_CSS = """
.page.front { background: #000; }
.front .art { position: absolute; left: 0; right: 0; top: .78in; bottom: .5in; background: url(boxart-screen.jpg) center 58% / cover no-repeat; }
.front .name { position: absolute; left: .26in; right: .26in; top: .2in; display: flex; align-items: baseline; justify-content: space-between; }
.front h1 { font-size: 40px; letter-spacing: .01em; }
.front h1 span { color: var(--amber); }
.front .brand { font-size: 6.5px; letter-spacing: .3em; color: var(--dim); }
.front .bands { position: absolute; left: 0; right: 0; top: .66in; height: .12in; }
.front .foot { position: absolute; left: .26in; right: .26in; bottom: .22in; display: flex; justify-content: space-between;
  font: 700 7.5px/1 var(--cond); letter-spacing: .22em; text-transform: uppercase; }
.end { background: #000; }
.end .bands { position: absolute; left: 0; right: 0; top: 0; height: .1in; }
.end h1 { position: absolute; left: .2in; top: .22in; font-size: 24px; }
.end h1 span { color: var(--amber); }
.end .brand { position: absolute; right: .2in; top: .3in; font-size: 6px; letter-spacing: .3em; color: var(--dim); }
"""


def label():
    body = """<div class="page front">
  <div class="name"><h1>Please <span>go on</span></h1><span class="brand over">Retroverse Studios</span></div>
  <div class="bands"></div>
  <div class="art"></div>
  <div class="foot"><span>A detective game you play by talking</span><span>128K</span></div>
</div>"""
    page("label", "PLEASE GO ON: the label", 3.65, 3.0, LABEL_CSS, body)
    body = """<div class="page end">
  <div class="bands"></div>
  <h1>Please <span>go on</span></h1><span class="brand over">Retroverse Studios</span>
</div>"""
    page("label-end", "PLEASE GO ON: the end label", 3.0, 0.65, LABEL_CSS, body)


def chrome(*args):
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--disable-gpu",
                    "--virtual-time-budget=10000", *args], check=True, capture_output=True)


def render(name, w, h, dpi, pages=1):
    """build/print/name.html to downloads/please-go-on-name.pdf, and a PNG of each page."""
    html = "file://" + os.path.join(OUT, name + ".html")
    pdf = os.path.join(DOWN, f"please-go-on-{name}.pdf")
    chrome("--no-pdf-header-footer", f"--print-to-pdf={pdf}", html)
    made = [pdf]
    for n, part in zip(range(pages), "ab"):
        png = os.path.join(DOWN, f"please-go-on-{name}{'' if pages == 1 else '-' + ('front', 'back')[n]}.png")
        chrome(f"--window-size={round(w * 96)},{round(h * 96)}",
               f"--force-device-scale-factor={dpi / 96}", f"--screenshot={png}",
               html + (f"#{part}" if pages > 1 else ""))
        made.append(png)
    for f in made:
        print(f"print_art: {os.path.relpath(f, ROOT)}, {os.path.getsize(f) // 1024}K")
    return made[1:]


def thumb(png, name, width=600):
    """A small JPEG of a page for the landing page, in assets/."""
    im = Image.open(png).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(os.path.join(ROOT, "assets", name), quality=86, optimize=True)


def main():
    if not os.path.exists(CHROME):
        sys.exit(f"Chrome not found at {CHROME}. Set $CHROME.")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(DOWN, exist_ok=True)
    shutil.copy(os.path.join(ROOT, "art", "boxart-screen.jpg"), OUT)
    for name in ("shelf", "reply", "signs-reply"):
        big(Image.open(os.path.join(ROOT, "assets", name + ".png")), name + ".png")
    if "--pages" not in sys.argv:
        openings()
    poster()
    box()
    label()
    thumb(render("poster", 18, 24, 150)[0], "extra-poster.jpg")
    thumb(render("box", 5.625, 7.5, 300, pages=2)[0], "extra-box.jpg")
    thumb(render("label", 3.65, 3.0, 300)[0], "extra-label.jpg")
    render("label-end", 3.0, 0.65, 300)


if __name__ == "__main__":
    main()
