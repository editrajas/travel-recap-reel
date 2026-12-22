# Cut-outs that look real

## Choosing
Think of what the place is known for, then look for it in their own photos: mountains → clouds; a historic city → domes, gate, flag; river or sea → boat, ship, water; night → a lit bridge; forest → leaves and branches; hills → a cliff. Ordinary photos are full of usable parts: the tree at the edge, the sky above a temple.

Use only their pictures. If the right thing is not there (they want a monument they did not photograph), say so and ask them for a picture. Do not fetch one from the web without asking.

Avoid strangers' faces, number plates, signboards with names and phone numbers. Handle flags and religious objects with care: whole, right colours, never cropped oddly or half hidden.

## cutouts.json
A list. All positions are 0 to 1 of the whole photo, x then y. `cut.py P --grid img_0030` draws a grid on a photo so you can read positions off it (`--t` seconds for a video).
```json
[{"name":"fort","id":"img_0030","mode":"sky","box":[0,0.35,0.8,0.72],"on":"#f3e2d8"},
 {"name":"cloud1","id":"img_0018","mode":"cloud","box":[0,0.12,0.32,0.66],"ellipses":[[0.2,0.58,0.62,0.36]],"on":"#a9c9de"},
 {"name":"leaf","id":"img_0028","mode":"leaves","box":[0.7,0,1,0.34],"fade":[{"side":"bottom"}]},
 {"name":"rocks","id":"img_0002","mode":"outline","points":[[0,0.54],[0.17,0.49],[0.3,0.45],[1,0.49],[1,1],[0,1]]}]
```
| Mode | For | Tune with |
|---|---|---|
| `sky` | Something solid in front of a brighter sky | `lo`, `hi`: brightness (0-255) where the object ends and the sky begins, found automatically. Raise both if pale domes get eaten, lower them if sky stays. `hole`: smallest patch of sky inside (between pillars) that is cleared |
| `leaves` | Leaves and thin branches against light | `lo`, `hi` |
| `cloud` | White cloud in a blue sky | `ellipses` `[cx,cy,rx,ry]` inside the box, softly limiting the area; `sat_hi` lower if blue remains |
| `outline` | Anything on a busy background: rocks, a boat, a person's own things | `points`, 15 to 30 of them along the edge |
| `plain` | A strip that needs only faded edges | `fade` |

Any mode: `points` keeps only the inside of an outline, `drop` is a list of outlines to remove, `fade` softens a side (`side`, `from`, `to`), `bright` and `color` adjust the tone (1 = unchanged), `on` is the preview background: use the section's `bg`, because an edge that is clean on grey can glow on a dark colour.

## What goes wrong
- **A straight edge where the photo ended.** The tool warns "straight cut on left". Put that side off the screen (`bottom-left` for left, `bottom` for the lower edge), or cut a natural edge.
- **A soft, smudgy top** looks dirty on a plain background. Trace it with `outline`.
- **Floating trees.** Let the foot of a tree go below the screen instead of fading it.
- **Oval, blurry clouds.** Choose clouds with a crisp natural edge and let only the hidden side fade.
- **Colour cast.** Sky haze turns domes grey-blue; raise `color` a little. Keep the real colour of the thing.
- **Too much.** Two or three clouds and one object are enough. A full busy picture behind the photos (a whole forest) competes with them; plain colour or sky is calmer.

Always look at the preview at full size, then at the element in a real frame.
