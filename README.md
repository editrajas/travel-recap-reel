# Travel Recap Reel

Turn a folder of photos and videos plus one song into a beat-synced vertical reel (1080x1920, 30 fps), made with Claude Code. Photos gather in a spinning round, fly through 3D carousels, tunnels and walls, and real cut-outs from your own pictures frame the shots.

Apni photos, videos aur ek gaane se beat par chalne wali recap reel banao, Claude Code ke saath.

## Kaise use karein / How to use

1. **Code > Download ZIP** dabao aur ZIP extract karo. *(Download and extract.)*
2. `1 - Photos aur Videos` mein photos daalo, `2 - Gaana` mein apna gaana. *(Add your photos and your song.)*
3. Claude app ke Code tab mein ye folder kholo. *(Open this folder in Claude Code.)*
4. Likho: **meri photos se reel bana do** *(or "make a reel from my photos")*

Claude shows you frames first and renders the full reel only after your OK. The video lands in `3 - Reel`.

## Needs

Python 3.9+, ffmpeg, and Chrome or Edge. Claude checks this and asks before installing anything.

## Good to know

- Your original photos are only read, never changed. The reel is rendered on your own computer.
- Claude cannot hear the song: tell it the second where the famous line starts.
- No song is included. Use music you have the right to use.
- Photos, songs and reels are listed in `.gitignore`, so they are not uploaded if you push your own copy.

The bundled font, League Gothic, is under the SIL Open Font License (`.claude/skills/travel-recap-reel/assets/OFL.txt`).
