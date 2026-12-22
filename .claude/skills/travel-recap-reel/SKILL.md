---
name: travel-recap-reel
description: Turn anyone's folder of photos and videos plus one song into a beat-synced vertical recap reel (1080x1920, 30 fps) with clean After Effects style motion graphics - an opening where many photos gather in a spinning round, tall titles, 3D photo carousels, tunnels and walls, and real cut-outs from the person's own pictures (clouds, domes, trees, boats, bridges) around the frames. Use this whenever someone gives photos or clips and wants a travel reel, trip recap, year recap, "my 2026", wedding or college memories reel, photo dump video, month by month or place by place montage, or says things like "meri photos se reel bana do", "same reel banao", "trip ka video banao", even if they never say "recap" or "skill". Prefer it over a plain slideshow.
---

# Travel recap reel

You make a finished reel from someone's own photos, clips and song. Everything runs on their computer; nothing is uploaded. Reply in the person's language and script (Hinglish gets Hinglish).

Each frame is a web page drawn from its frame number, so the result is exact and repeatable: `assets/recap.html` draws it, Chrome saves it, ffmpeg joins the frames with the song. The look is already designed. Your job is the judgement: which photos, which part of the song, which cut-outs, which words.

Below, `PY` is a Python that passes step 0, `S` is this skill's `scripts` folder and `P` is the project folder. Quote all paths.

## 0. Check the computer
`PY S/check.py`. If something is missing, tell the person what it is and ask before installing. The Python libraries can go in a private environment: `python -m venv <folder>`, then its own pip with `pillow numpy scipy librosa` (`pillow-heif` too for iPhone photos).

## 1. Ask for what only they know, in one message
1. The folder with photos and videos.
2. The song as a file they are allowed to use, and **the second where the famous line starts**. You cannot hear music, so never claim to have recognised a line; ask.
3. Hook text for the opening (two short lines) and the closing line. Offer two or three ideas if they have none.
4. The big title (default: the year), and any places or names the dates cannot tell you.

Do not wait for all of it: steps 2 and 3 can start with the photos alone.

## 2. Read the photos
`PY S/prep.py "PHOTOS" "P"` makes `library.json`, resized copies and a contact sheet per month in `P/sheets/`. `P` must be outside the photo folder: originals are only read, never changed.

Look at every sheet. Screen first, using `references/privacy.md`, then pick. More pictures are better than fewer: a strong reel shows 40 to 55 for 45 to 55 seconds. Group them into sections by place or month, in time order, 3 to 13 shots each. Show the person the picks and what you left out and why.

## 3. Find the beat
`PY S/beats.py "SONG" "P" --hook 47.2`, where the number is the second the famous line starts: the big title then slams in on that line. Or `--start 43.5` to begin at a chosen point. Without either it lists the fullest stretches.

The song is used as **one uncut piece**. People notice a spliced song at once, even when the splice is on the beat, so fit the pictures to the music and never the other way round. If the tempo looks doubled, halved or wrong, compare the other readings it prints and pass `--bpm`.

## 4. Write the plan: `P/recap.json`
```json
{"title":"2026","hook":["POV: 2026","Ghoomne mein nikal gaya"],"closing":["Picture abhi","baaki hai","mere dost"],
 "sections":[
  {"title":"Kedarnath","sub":"June","look":"tunnel","bg":"#a9c9de","ink":"#0d2230",
   "shots":[["img_0011",1],["img_0010",1],["img_0015",2],{"id":"vid_0011","beats":2,"in":4.5}],
   "props":[{"cut":"cloud1","place":"bottom-right","drift":-9},{"cut":"cloud2","place":"bottom-left","drift":9}]}]}
```
Every field, look and place is in `references/plan.md`; read it before writing the plan. In short: 1 beat per ordinary shot, 2 for good ones, 3 for the best, and end a section on a strong one held 2 or 3 beats. Never put two sections with the same look next to each other; variety is what keeps it from feeling like a template.

## 5. Cut-outs
Real pieces of their own photos around the frames are what make the reel feel made for them. Read `references/cutouts.md`, list the cuts in `P/cutouts.json`, run `PY S/cut.py "P"` and look at `P/cut/preview.jpg` closely. One or two good cut-outs per section, tied to the place. A section with none is better than one with a ragged edge.

## 6. Build, then show frames before rendering everything
```
PY S/build.py "P"
PY S/render.py "P" --frames 60,100,140,<the frames build.py suggests> --sheet stills.jpg
```
Check the sheet yourself first: titles whole and not covering photos, faces not hidden by cut-outs, no straight cut edges, videos showing the right moment, nothing private. Frames caught mid-move are blurred on purpose; check a few frames earlier or later before calling it a fault.

Then send the sheet and wait for the person's OK. A full render takes minutes and it is their reel; if cut-outs are new to them, a short test clip says more than stills: render a range, then `finish.py "P" "P/test.mp4" --only 445-717`.

## 7. Render and finish
```
PY S/render.py "P"
PY S/finish.py "P" "P/my-reel-v1.mp4"
```
Run the render in the background if commands have a time limit. It keeps frames that did not change, so after a small edit just run build, render and finish again: only the changed part is redone. finish.py will not overwrite; use v2, v3 and so on, so the person can always go back.

Look at the `-check.jpg` it makes and read its printed checks. Send the video and say what is in it, what you left out, and that you checked pictures and timing but cannot hear the song, so they should play it once with sound.

## Handling changes
- Do exactly what was asked and leave the rest alone. "Remove the trees" means the trees, not a redesign.
- If they send several changes in a row, collect them into one new version.
- When they say a song or cut feels wrong, trust them over the measurements.

## Posting
There is a `-no-music.mp4` copy next to the video. Apps may mute a song that is baked in; adding the same song inside the app from the printed start second keeps every cut on the beat. If other people's faces are clearly visible, remind the person to ask them before posting.
