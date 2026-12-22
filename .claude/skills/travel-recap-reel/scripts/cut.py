"""cut.py PROJECT [--only name,name]   cuts the elements listed in PROJECT/cutouts.json -> cut/*.png + cut/preview.jpg
cut.py PROJECT --grid ID [--t SEC]      shows a photo with a 0-1 grid, for boxes and outlines"""
import argparse,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageEnhance
from scipy import ndimage as nd
from common import *
a=argparse.ArgumentParser();a.add_argument("proj");a.add_argument("--only");a.add_argument("--grid");a.add_argument("--t",type=float);A=a.parse_args();proj=Path(A.proj);lib=library(proj);(proj/"cut").mkdir(exist_ok=True)
def pic(i,t=None):
    e=lib[i];return open_image(e["src"]) if e["type"]=="img" else frame_at(e,e["dur"]*.4 if t is None else t)
if A.grid:
    im=pic(A.grid,A.t);im.thumbnail((1500,1500));d=ImageDraw.Draw(im);w,h=im.size
    for k in range(20):
        c="yellow" if k%2==0 else "#777700";d.line([(k*w/20,0),(k*w/20,h)],fill=c);d.line([(0,k*h/20),(w,k*h/20)],fill=c)
        if k%2==0: d.text((k*w/20+3,2),f"x{k/20:.1f}",fill="red");d.text((2,k*h/20+2),f"y{k/20:.1f}",fill="red")
    im.save(proj/"cut/grid.jpg",quality=90);print("cut/grid.jpg");sys.exit()
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def noise(h,w):
    r=np.random.default_rng(5);n=sum(nd.zoom(r.normal(size=(h//s+3,w//s+3)),s,order=1)[:h,:w]*s for s in(140,60,24,10));return n/np.abs(n).max()
def otsu(L):
    c,e=np.histogram(L,128);m=(e[1:]+e[:-1])/2;w=np.cumsum(c);s=np.cumsum(c*m);v=(s[-1]*w-s*w[-1])**2/np.maximum(w*(w[-1]-w),1);return m[int(np.argmax(v))]
def biggest(m,least=0):
    l,_=nd.label(m);c=np.bincount(l.ravel());c[0]=0;return np.isin(l,np.where(c>=max(least,1))[0]) if least else l==c.argmax()
def poly(pts,w,h,soft):
    M=Image.new("L",(w*2,h*2),0);ImageDraw.Draw(M).polygon([(x*w*2,y*h*2) for x,y in pts],fill=255);return nd.gaussian_filter(np.asarray(M.resize((w,h),Image.LANCZOS))/255.,soft)
def cut(o):
    im=pic(o["id"],o.get("t"));W,H=im.size;b=o.get("box",[0,0,1,1]);im=im.crop([int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H)]);k=min(1,1500/im.width,1900/im.height);im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS)
    A_=np.asarray(im).astype(float);h,w=A_.shape[:2];L=A_@[.299,.587,.114];mode=o.get("mode","sky");T=otsu(L);lo,hi=o.get("lo",T-22),o.get("hi",T+22);loc=lambda p:[((x-b[0])/(b[2]-b[0]),(y-b[1])/(b[3]-b[1])) for x,y in p]
    if mode=="sky":      # something solid in front of a brighter sky: buildings, mountains, statues
        G=nd.gaussian_filter(L,.6);sky=G>(lo+hi)/2;l,_=nd.label(sky);c=np.bincount(l.ravel());c[0]=0;edge=set(np.unique(l[0]))|set(np.unique(l[:h//2,0]))|set(np.unique(l[:h//2,-1]));sk=np.isin(l,[q for q in range(1,len(c)) if q in edge or c[q]>o.get("hole",1500)])
        ob=biggest(~sk,o.get("min",4000));near=nd.binary_dilation(sk,iterations=3)&nd.binary_dilation(ob,iterations=2);a=nd.gaussian_filter(np.where(near,np.minimum(1,1-ss(G,lo,hi)),ob*1.),.7)
    elif mode=="leaves": a=1-ss(L,lo,hi)   # every leaf darker than the light behind it
    elif mode=="cloud":  # white cloud out of a blue sky, with a ragged natural edge
        mx,mn=A_.max(2),A_.min(2);a=(1-ss((mx-mn)/(mx+1),o.get("sat_lo",.14),o.get("sat_hi",.40)))*ss(A_.mean(2),o.get("lo",125),o.get("hi",195));yy,xx=np.mgrid[:h,:w];f=np.zeros((h,w));N=noise(h,w)*.38
        for cx,cy,rx,ry in o.get("ellipses",[[.5,.5,.5,.5]]): f=np.maximum(f,1-ss(np.hypot((xx/w-cx)/rx,(yy/h-cy)/ry)+N,.55,1))
        a=nd.gaussian_filter(a*f,1.2);im=Image.fromarray(np.clip(255-(255-A_)*.8,0,255).astype("uint8"))
    elif mode=="outline": a=poly(loc(o["points"]),w,h,1)
    elif mode=="plain": a=np.ones((h,w))
    else: raise ValueError(f"unknown mode {mode}")
    if mode!="outline" and o.get("points"): a=a*poly(loc(o["points"]),w,h,3)       # keep only inside this outline
    for p in o.get("drop",[]): a=a*(1-poly(loc(p),w,h,2))                            # remove these areas
    for f in o.get("fade",[]):
        yy,xx=np.mgrid[:h,:w];v={"top":1-yy/h,"bottom":yy/h,"left":1-xx/w,"right":xx/w}[f["side"]]+noise(h,w)*f.get("rough",.1);a=a*(1-ss(v,f.get("from",.6),f.get("to",.95)))
    im=ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(o.get("bright",1.1))).enhance(o.get("color",1.15));out=im.convert("RGB");out.putalpha(Image.fromarray((np.clip(a,0,1)*255).astype("uint8")))
    bb=out.getchannel("A").point(lambda v:255 if v>12 else 0).getbbox()
    if not bb: raise ValueError("nothing left after cutting: change lo/hi or the box")
    out=out.crop(bb);out.save(proj/"cut"/f"{o['name']}.png")
    e=np.asarray(out.getchannel("A"));flat=[n for n,v in(("left",e[:,0]),("right",e[:,-1]),("top",e[0])) if (v>200).mean()>.25];return out,flat
J=[o for o in load(proj/"cutouts.json") if not A.only or o["name"] in A.only.split(",")]
def safe(o):
    try: return o,cut(o),None
    except Exception as x: return o,None,x
with ThreadPoolExecutor(4) as ex: Rz=list(ex.map(safe,J))
S=Image.new("RGB",(4*480,-(-len(J)//4)*430),"#111");d=ImageDraw.Draw(S)
for i,(o,r,x) in enumerate(Rz):
    X,Y=i%4*480,i//4*430
    if x: print(f"{o['name']}: FAILED, {x}");continue
    t=r[0].copy();c=Image.new("RGB",(472,400),o.get("on","#dfe6ea"));t.thumbnail((460,390));c.paste(t,(6,5),t);S.paste(c,(X+4,Y+26));d.text((X+6,Y+6),f"{o['name']} {r[0].size}",fill="yellow")
    print(o["name"],r[0].size,("straight cut on "+", ".join(r[1])+": keep that side off the screen") if r[1] else "")
S.save(proj/"cut/preview.jpg",quality=90);print("cut/preview.jpg")
