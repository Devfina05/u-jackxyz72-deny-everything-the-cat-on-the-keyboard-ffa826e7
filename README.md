# Wasn't Me!

[![make.fun](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/Devfina05/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/Devfina05/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

Entry for the make.fun bounty [Deny Everything: The Cat on the Keyboard](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7).

One frame, one denial: a huge orange tabby sits squarely on the keyboard,
one paw still planted on the keys and the other raised in protest, pleading
side-eye and all — while the monitor behind it glows with three rows of
keyboard gibberish and the truly damning detail: the e-mail **TO: BOSS** is
already marked **SENT!** Its tail tip rests on the red ENTER key, two keycaps
have popped clean off the board, and a single guilty sweat drop flies.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024×1024 PNG, well under 1 MiB; falls back to
`./entry.png` where `/output` is not writable). Pure Python standard library —
a small scanline rasterizer (ellipses, polygons, capsules, arcs, a 5×7 bitmap
font) rendered at 2× and box-downsampled for clean edges. No network, no
assets, deterministic.
