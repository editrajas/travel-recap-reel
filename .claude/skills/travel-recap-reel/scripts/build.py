"""build.py PROJECT  -> turns recap.json + beats.json into data.js for the page, and prints the timing"""
import sys,shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from common import *
proj=Path(sys.argv[1]);R=load(proj/"recap.json");lib=library(proj);bt=load(proj/"beats.json")["beats"];here=Path(__file__).resolve().parent.parent;err=[];warn=[]
LOOK={"carousel":("spin","up"),"helix":("up","zoom"),"tunnel":("zoom","zoom"),"deck":("gather","left"),"wall":("zoom","zoom")};ORDER=["carousel","helix","tunnel","deck","carousel","wall","deck","helix"]
PAL=[("#eef0e6","#1c2a18"),("#f1ebe2","#2a1d12"),("#a9c9de","#0d2230"),("#0d1526","#ffffff"),("#f3e2d8","#3a120a"),("#e3eaf4","#101a2c"),("#f6e4d3","#33190a"),("#0f2420","#ffffff")]
secs=R["sections"];n=len(secs);cb=R.get("round_before","auto");cb=(round(n*.6) if n>=4 else None) if cb=="auto" else cb
beat=12;media={};clips={};used=[];S=[];climax=None
def key(it): return it["id"] if lib[it["id"]]["type"]=="img" else f"{it['id']}@{it.get('in',0)}"
for k,s in enumerate(secs):
    if cb is not None and k==cb: climax=beat;beat+=7
    fm=s.get("look") or ORDER[k%8]
    if fm not in LOOK: err.append(f"section {k+1}: look must be one of {', '.join(LOOK)}");continue
    i,o=LOOK[fm]
    if k+1==n or cb==k+1: o="shrink"
    a=beat;at=[];it=[];titles=[]
    for x in s["shots"]:
        x={"id":x[0],"beats":x[1]} if isinstance(x,list) else x
        if x["id"] not in lib: err.append(f"section {k+1}: {x['id']} is not in library.json");continue
        if x.get("title"): titles.append([x["title"],x.get("sub",""),beat])
        e=lib[x["id"]];at.append(beat);it.append(key(x));beat+=x.get("beats",1);media.setdefault(x["id"],{"ar":e["ar"],"img":f"media/img/{x['id']}.jpg","thumb":f"media/thumb/{x['id']}.jpg"})
        if x.get("pos"): media[x["id"]]["pos"]=x["pos"]
        used.append(x["id"])
        if e["type"]=="vid":
            q=clips.setdefault(key(x),{"e":e,"in":float(x.get("in",0)),"at":[],"crop":x.get("pos")});q["at"].append((at[-1],beat))
    if not s.get("title") and not titles: err.append(f"section {k+1} has no title")
    if s.get("title"): titles.insert(0,[s["title"],s.get("sub",""),a])
    if len(it)<2: warn.append(f"section {k+1} has {len(it)} shot(s); 3 or more look right")
    bg,ink=next(p for p in PAL[k%8:]+PAL if not S or p[0]!=S[-1]["bg"]);S.append({"a":a,"b":beat,"fm":fm,"in":s.get("in",i),"out":s.get("out",o),"titles":titles,"bg":s.get("bg",bg),"ink":s.get("ink",ink),"it":it,"at":at,"_p":s.get("props",[])})
end=beat;total=end+6
if err: sys.exit("Fix recap.json:\n  "+"\n  ".join(err))
if len(bt)<total+3: sys.exit(f"The song is too short from here: {total} beats needed, {len(bt)-3} left. Start earlier or use fewer shots.")
g=lambda k:bt[k]
# cut-outs: a place name gives good numbers; any number written in the plan wins
def prop(p,s):
    f=proj/"cut"/f"{p['cut']}.png"
    if not f.exists(): err.append(f"cut/{p['cut']}.png is missing");return
    W,H=Image.open(f).size;pl=p.get("place","bottom");D={"bottom":(1240,"b",430,9),"bottom-left":(620,"l",440,14),"bottom-right":(620,"r",442,14),"behind":(1240,"b",-4000,6),"top-left":(460,"l",900,4),"top-right":(420,"r",900,4),"left":(420,"l",430,9),"right":(420,"r",430,9)}
    if pl not in D: err.append(f"place must be one of {', '.join(D)}");return
    w,side,z,par=D[pl];w=p.get("w",w);h=w*H/W;show=p.get("show",{"behind":850,"bottom":500}.get(pl,520));low=1920-min(h-15,show)
    x,y={"bottom":((1080-w)/2,low),"behind":((1080-w)/2,low),"bottom-left":(-w*.24,low),"bottom-right":(1080-w*.76,low),"top-left":(-w*.2,-40),"top-right":(1080-w*.8,-40),"left":(-w*.4,1100),"right":(1080-w*.6,1100)}[pl]
    at=s["a"]+p.get("from_beat",0);e=s["a"]+p["to_beat"] if "to_beat" in p else s["b"]
    return {"src":f"cut/{p['cut']}.png","x":p.get("x",x),"y":p.get("y",y),"w":w,"z":p.get("z",z),"side":p.get("side",side),"pl":p.get("parallax",par),"dr":p.get("drift",0),"sway":p.get("sway",0),"d":p.get("delay",0),"flip":p.get("flip",0),"at":at,"end":min(e,s["b"]),"org":{"top-left":"0% 0%","top-right":"100% 0%"}.get(pl,"50% 100%")}
for s in S: s["props"]=[q for q in(prop(p,s) for p in s.pop("_p")) if q]
if err: sys.exit("Fix recap.json:\n  "+"\n  ".join(err))
# video shots -> frames
def clip(kv):
    key_,q=kv;e=q["e"];need=max(int(g(b)-g(a))+22 for a,b in q["at"]);have=int((e["dur"]-q["in"])*30)-1;cut=max(g(b)-g(a) for a,b in q["at"])
    if have<cut: warn.append(f"{key_}: only {max(have,0)/30:.1f} s left in the video, the shot needs {cut/30:.1f} s; it will hold its last picture")
    cnt=max(1,min(need,have));ar=e["w"]/e["h"];w,h=(720,round(720/max(ar,.5625)/2)*2) if ar<.9 else (900,800);h=min(h,1160);d=proj/"media/clip"/key_.replace("@","_")
    q["n"]=cnt;q["ar"]=round(w/h,4);q["dir"]=f"media/clip/{d.name}";m=d/"made.json";want=[cnt,w,h,q["crop"]]
    if m.exists() and load(m)==want: return
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True);px,py=[float(v.strip("% "))/100 for v in (q["crop"] or "50% 50%").split()]
    run([tool("ffmpeg"),"-v","error","-ss",q["in"],"-i",e["src"],"-frames:v",cnt,"-an","-vf",f"{tonemap(e.get('hdr'))}fps=30,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-ow)*{px}:(ih-oh)*{py}","-q:v","3",d/"%04d.jpg"])
    got=len(list(d.glob("*.jpg")))
    if not got: raise RuntimeError(f"{key_}: no pictures from this video at {q['in']} s")
    q["n"]=got;save(m,want) if got==cnt else None
with ThreadPoolExecutor(3) as ex: list(ex.map(clip,clips.items()))
ring=list(dict.fromkeys(R.get("ring") or used))
for i in ring:
    if i not in lib: sys.exit(f"ring: {i} is not in library.json")
    e=lib[i];media.setdefault(i,{"ar":e["ar"],"img":f"media/img/{i}.jpg","thumb":f"media/thumb/{i}.jpg"})
if not R.get("ring"):
    import math;m=len(ring);st=next((s for s in range(max(1,int(m*.38)),m+1) if math.gcd(s,m)==1),1);ring=[ring[i*st%m] for i in range(m)]
hook=(R.get("hook") or [])+["",""]
frames=round(g(total))+9
D={"beats":bt[:total+4],"title":str(R.get("title","2026")),"hook":hook[:2],"closing":R.get("closing") or ["See you","next year"],"accent":R.get("accent","#e5160b"),"media":media,"clips":{k:{x:q[x] for x in("dir","n","ar")} for k,q in clips.items()},"ring":ring,"sections":S,"climax":climax,"end":end}
(proj/"data.js").write_text("window.DATA="+json.dumps(D,ensure_ascii=False)+";",encoding="utf-8");save(proj/"build.json",{"frames":frames,"seconds":round(frames/30,2)})
for f in("recap.html","League.ttf"): shutil.copy(here/"assets"/f,proj/f)
print(f"{frames/30:.1f} s, {frames} frames, {total} beats, {len(set(used))} photos and videos");tc=lambda k:f"{g(k)/30:5.1f}s f{round(g(k))}"
print(tc(0),"opening ring");print(tc(8),D["title"])
for s in S:
    if climax is not None and s["a"]==climax+7: print(tc(climax),"every photo joins the round")
    print(tc(s["a"])," / ".join(t[0] for t in s["titles"]),f"[{s['fm']}] {len(s['it'])} shots, {len(s['props'])} cut-outs")
print(tc(end)," ".join(D["closing"]));print("frames worth checking:",",".join(str(round(g(k))) for s in S for k in(s["a"]+1,(s["a"]+s["b"])//2,s["b"]-1)))
for w in warn: print("note:",w)
