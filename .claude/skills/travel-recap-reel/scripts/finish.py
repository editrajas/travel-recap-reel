"""finish.py PROJECT OUT.mp4 [--only 455-712]  -> video with the song in one uncut piece, a copy without music, and checks"""
import argparse
from common import *
a=argparse.ArgumentParser();a.add_argument("proj");a.add_argument("out");a.add_argument("--only");A=a.parse_args();proj=Path(A.proj);N=load(proj/"build.json")["frames"];b=load(proj/"beats.json");o=Path(A.out);ff=tool("ffmpeg")
f0,f1=(int(x) for x in A.only.split("-")) if A.only else (0,N-1);n=f1-f0+1;sec=n/30;st=b["start"]+f0/30
miss=[f for f in range(f0,f1+1) if not (proj/"frames"/f"f{f:05d}.png").exists()]
if miss: sys.exit(f"{len(miss)} frames missing (first {miss[0]}): run render.py again")
if o.exists(): sys.exit(f"{o.name} already exists: choose a new name, so the earlier version is kept")
wav=proj/"music/song.wav";m=run([ff,"-hide_banner","-ss",st,"-t",sec,"-i",wav,"-af","ebur128","-f","null","-"]).stderr;lu=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",m)[-1]);gain=max(-12,min(12,-14-lu))
silent=o.with_name(o.stem+"-no-music.mp4")
run([ff,"-v","error","-y","-framerate","30","-start_number",f0,"-i",proj/"frames/f%05d.png","-frames:v",n,"-c:v","libx264","-preset","veryfast","-crf","17","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",silent])
run([ff,"-v","error","-y","-i",silent,"-ss",st,"-t",sec,"-i",wav,"-map","0:v","-map","1:a","-af",f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false,afade=t=in:d=0.03,afade=t=out:st={max(0,sec-.5):.3f}:d=0.5","-c:v","copy","-c:a","aac","-b:a","256k","-ar","48000","-movflags","+faststart",o])
j=json.loads(run([tool("ffprobe"),"-v","error","-count_packets","-show_streams","-of","json",o]).stdout)["streams"];v,s=j[0],j[1];r=run([ff,"-hide_banner","-i",o,"-vf","scale=270:-1,blackdetect=d=0.03,freezedetect=n=0.0003:d=0.8","-af","ebur128=peak=true","-f","null","-"]).stderr
ok=int(v["nb_read_packets"])==n and abs(float(v["duration"])-float(s["duration"]))<.1
print(f"{o.name}: {v['width']}x{v['height']}, {sec:.1f} s, {v['nb_read_packets']}/{n} frames, sound {float(s['duration']):.1f} s, {re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]} LUFS, peak {re.findall(r'Peak:\s+(-?[\d.]+)',r)[-1]} dBFS")
bl=re.findall(r"black_start:([\d.]+)",r);fr=re.findall(r"freeze_start: ([\d.]+)",r);print("black pictures at:",bl or "none","| frozen at:",fr or "none")
sh=o.with_name(o.stem+"-check.jpg");run([ff,"-v","error","-y","-i",o,"-vf",f"fps={max(1,min(6,13/sec)) if sec<13 else 1},scale=196:-1,tile=13x{max(1,-(-int(sec+1)//13)) if sec>=13 else 1}","-frames:v","1",sh]);print("look at",sh.name);sys.exit(not ok)
