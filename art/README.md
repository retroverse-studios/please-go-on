# The paintings

**The box painting is made, 2026-12-02.** `boxart.jpg` is a library at night: a brass lamp, a green sea and a ship through the window, shelves of old books and an old monitor. `boxart-screen.jpg` is the same with the cartridge's real title screen put on the monitor, which is the one the box, the label and the landing page's downloads use (`tools/print_art.py`).

It was made with limn and the SDXL model `juggernautXL_v9` on the author's own machine, at 896 by 1152, seed 1871, with the negative prompt below. The prompt (in `boxart.json`) asked for four books with their scenes rising from them; the model painted the library and the terminal and left those out. Seed 47 of the same prompt was a close second. The lighthouse prompt below was tried with seeds 47 and 1871 and not used: both times the model lit the lamp, and the story needs it dark.

The title screen goes on the monitor in Python, with `tools/box_screen.py`: `assets/title.png` cropped to its picture, scaled into the screen's rectangle (343, 569 to 551, 767), brightened, with a soft glow and rounded corners, over near black. `make print` does it again each time, so the box shows the title as it is now. It has been the title in colour since 2026-12-28.

The landing page shows this box at the top, under the trailer, since 2026-12-28. The rest are still to make.

Wanted:

- `key.jpg`, 1344 by 768: the wide painting for the top of the case section.
- `abel.jpg`, `tom.jpg`, `nell.jpg`, `fenwick.jpg`, 1152 by 896: one for each witness card.

Every prompt begins `1981 vintage video game box art, epic airbrushed painting:` and ends `rich saturated gouache and airbrush, dramatic rim light, 1980s pulp illustration, no text`, with this negative prompt:

    text, letters, numbers, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime

| Painting | The middle of the prompt |
|---|---|
| `boxart.jpg` | a tall red and white striped lighthouse on a black rock in a stormy sea at night, the lantern room at the top is completely dark with no beam, a full moon behind racing clouds, a small wooden sailing boat broken on jagged reef rocks below with one tiny lantern glowing, a single lit window in the keeper's cottage, rain, huge waves, mystery and dread |
| `key.jpg` | a lonely Victorian lighthouse on a rock far out at sea at night, its lamp dark, a wrecked supply boat on the reef in the foreground, a stormy sky with a pale moon, a lantern-lit figure climbing the outside stair, vast scale, mystery |
| `abel.jpg` | an old Victorian lighthouse keeper with a white beard and a heavy wool coat sitting by an iron stove, lamplight on his face, kind eyes looking into the distance as if remembering another night, a storm at the round window |
| `tom.jpg` | a young Victorian assistant lighthouse keeper in shirtsleeves and braces, guarded and tired, polishing a great brass lamp lens at the top of the tower, a bottle half hidden behind a coil of rope, night outside |
| `nell.jpg` | a young Victorian woman in a plain dress and shawl pouring tea in a lighthouse cottage kitchen, a bright helpful smile, ink on her fingers, a logbook open on the table beside the teapot |
| `fenwick.jpg` | a stern Victorian inspector in a black frock coat and spectacles at a desk in a lighthouse watch room, a stack of ledgers and an oil can, a pen raised, morning light after a storm |

The model cannot spell, so the prompts ask for no lettering and all the type is set afterwards. Write down the seed and model for each one kept, as Many Worlds does, and say what the model did not paint.

The paintings will be under CC BY-NC-SA 4.0: `LICENSE-DOCS`.
