# recap.json

## Top level
| Field | Meaning | Default |
|---|---|---|
| `title` | Big word that slams in at beat 8. Short is stronger: a year, "GOA", "SHAADI" | `2026` |
| `hook` | Up to two lines shown while the red dot bounces, about 3 s. Second line is in the accent colour | none |
| `closing` | 1 to 4 short lines inside the last ring, about 8 to 14 letters each. The last is in the accent colour | See you / next year |
| `accent` | Colour of the dot, title screen and accents, `#rrggbb` | `#e5160b` |
| `round_before` | Number of the section (counting from 0) before which every photo joins a 7-beat round, or `null` for none. Put it before the biggest hit of the song | about 60% in, when there are 4 or more sections |
| `ring` | Ids for the rings, best and most varied first | all used pictures, mixed |
| `sections` | See below | |

Length in beats = 12 (opening) + all shots + 7 (round) + 6 (ending). Seconds = beats x 60 / BPM. Aim for 45 to 55 s.

## Section
| Field | Meaning |
|---|---|
| `title`, `sub` | Place or month, and a small line under it. Long titles shrink to fit. Hindi and other scripts work |
| `look` | `carousel` photos turn in a circle, good for landscape pictures and few shots · `helix` a rising spiral · `tunnel` flies through floating photos, good for many shots · `deck` a stack thrown off card by card, good for 3 to 5 strong shots · `wall` the camera flies over a wall of photos, good for 8 or more |
| `bg`, `ink` | Background and title colour, `#rrggbb`. Take them from the place: sky blue for mountains, warm sand for forts, near-black for night. Contrast must be strong |
| `shots` | List of `["id", beats]`, or an object, see below |
| `props` | Cut-outs, see below |

`look`, `bg` and `ink` have good defaults that change from section to section.

## Shot
`{"id":"vid_0011","beats":2,"in":4.5,"pos":"50% 30%","title":"January","sub":"2026"}`
- `in`: second of the video where the clip starts. Look for a moment where something moves. The first second of a clip is often shaky.
- `pos`: which part to keep when a picture is cropped (rings crop to about 4:5, landscape clips to 9:8). `50% 25%` keeps a face near the top.
- `title`, `sub`: changes the heading from this shot on, for example December to January inside one section.

## Cut-out in a section
`{"cut":"fort","place":"bottom","w":1330}`

Places: `bottom` full width in front · `behind` full width behind the photos · `bottom-left`, `bottom-right`, `left`, `right` from the sides · `top-left`, `top-right` above the title strip, for leaves and small clouds.

Optional: `w` width in px (screen is 1080) · `show` how many px of its height rise above the bottom edge · `x`, `y` exact position · `drift` px per second sideways (clouds: 6 to 14, towards the middle) · `sway` degrees (leaves 1.5, a boat 1.4) · `flip` 1 to mirror · `from_beat`, `to_beat` counted from the start of the section, to appear later or leave early · `delay` frames, to let several arrive one after another · `side` `l`, `r` or `b` to change where it slides in from · `z` depth: below 0 behind, 400 to 460 in front, 900 above the title strip.

The best photo stands around x 100 to 980, y 500 to 1600, and the heading at y 90 to 440. Keep cut-outs to the corners and the bottom 400 px so they frame the photo instead of covering it. If a cut-out shows the same thing as the next photo, end it with `to_beat` before that photo arrives.
