"""prep.py PHOTO_FOLDER PROJECT  -> resized copies, library.json and one contact sheet per month. The photo folder is only read."""
import sys,re,datetime as dt
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from common import *
IMG={".jpg",".jpeg",".png",".webp",".heic",".heif",".bmp",".tif",".tiff"};VID={".mp4",".mov",".m4v",".mkv",".webm",".avi",".3gp"}
if len(sys.argv)!=3: sys.exit(__doc__)
src,proj=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve()
if not src.is_dir(): sys.exit(f"no such folder: {src}")
if proj==src or src in proj.parents: sys.exit("Put the project folder outside the photo folder, so the originals are never touched.")
for d in("img","thumb"): (proj/"media"/d).mkdir(parents=True,exist_ok=True)
(proj/"sheets").mkdir(exist_ok=True)
def name_date(p):
    m=re.search(r"(20\d\d)[-_]?(0[1-9]|1[0-2])[-_]?(0[1-9]|[12]\d|3[01])(?:[-_ T]?([01]\d|2[0-3])[-_.]?([0-5]\d))?",p.name)
    return f"{m[1]}-{m[2]}-{m[3]}T{m[4] or '12'}:{m[5] or '00'}" if m else None
def mtime(p): return dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%dT%H:%M")
def read(p):
    try:
        if p.suffix.lower() in IMG:
            if p.suffix.lower() in(".heic",".heif"): import pillow_heif;pillow_heif.register_heif_opener()
            with Image.open(p) as im:
                ex=im.getexif();d=ex.get_ifd(0x8769).get(36867) or ex.get(306)
            d=str(d).strip().replace(":","-",2).replace(" ","T")[:16] if d and str(d)[:2] in("19","20") else None
            return {"type":"img","src":str(p),"date":d or name_date(p) or mtime(p),"dated":bool(d or name_date(p))}
        j=json.loads(run([tool("ffprobe"),"-v","error","-show_streams","-show_format","-of","json",p]).stdout);v=next(s for s in j["streams"] if s["codec_type"]=="video")
        rot=abs(int(next((s["rotation"] for s in v.get("side_data_list",[]) if "rotation" in s),0)));w,h=v["width"],v["height"]
        if rot in(90,270): w,h=h,w
        c=(j["format"].get("tags") or {}).get("creation_time","")[:16];d=name_date(p) or (c if c[:2]=="20" else None)
        return {"type":"vid","src":str(p),"date":d or mtime(p),"dated":bool(d),"w":w,"h":h,"dur":round(float(j["format"]["duration"]),2),"hdr":v.get("color_transfer") in("smpte2084","arib-std-b67")}
    except Exception as e: return {"error":f"{p.name}: {e}"}
files=[p for p in sorted(src.rglob("*")) if p.is_file() and p.suffix.lower() in IMG|VID and not p.name.startswith("._")]
with ThreadPoolExecutor(6) as ex: L=list(ex.map(read,files))
bad=[e["error"] for e in L if "error" in e];L=sorted((e for e in L if "error" not in e),key=lambda e:e["date"])
# ids stay with their file when prep runs again after more photos are added
old={e["src"]:e["id"] for e in load(proj/"library.json")} if (proj/"library.json").exists() else {}
top={t:max([int(i[4:]) for i in old.values() if i.startswith(t)] or [0]) for t in("img","vid")}
for e in L:
    if e["src"] in old: e["id"]=old[e["src"]]
    else: top[e["type"]]+=1;e["id"]=f"{e['type']}_{top[e['type']]:04d}"
def make(e):
    try:
        im=open_image(e["src"]) if e["type"]=="img" else frame_at(e,e["dur"]*.4)
        e["w"],e["h"]=(im.size if e["type"]=="img" else (e["w"],e["h"]));e["ar"]=round(im.width/im.height,3)
        a=im.copy();a.thumbnail((1440,1440),Image.LANCZOS);a.save(proj/"media/img"/f"{e['id']}.jpg",quality=92)
        a.thumbnail((430,430),Image.LANCZOS);a.save(proj/"media/thumb"/f"{e['id']}.jpg",quality=88)
    except Exception as x: e["error"]=f"{Path(e['src']).name}: {x}"
with ThreadPoolExecutor(6) as ex: list(ex.map(make,L))
bad+=[e["error"] for e in L if "error" in e];L=[e for e in L if "error" not in e]
save(proj/"library.json",L)
try: F=ImageFont.load_default(20)
except TypeError: F=ImageFont.load_default()
for s in (proj/"sheets").glob("*.jpg"): s.unlink()
M={}
for e in L: M.setdefault(e["date"][:7],[]).append(e)
for m,es in M.items():
    for k in range(0,len(es),24):
        part=es[k:k+24];S=Image.new("RGB",(6*330,-(-len(part)//6)*370),"#181818");d=ImageDraw.Draw(S)
        for i,e in enumerate(part):
            t=Image.open(proj/"media/thumb"/f"{e['id']}.jpg");t.thumbnail((320,320));x,y=i%6*330+5,i//6*370;S.paste(t,(x,y+32));d.text((x,y+5),e["id"]+(f"  {e['dur']:.0f}s" if e["type"]=="vid" else "")+"  "+e["date"][8:10],fill="yellow",font=F)
        n=f"{m}-{k//24+1}.jpg";S.save(proj/"sheets"/n,quality=88);print(f"sheets/{n}: {len(part)} items")
print(f"{sum(e['type']=='img' for e in L)} photos, {sum(e['type']=='vid' for e in L)} videos, {len(M)} month(s)")
u=[e["id"] for e in L if not e["dated"]]
if u: print("date guessed from the file's own time, check the month:",", ".join(u))
if bad: print("could not read:\n  "+"\n  ".join(bad))
