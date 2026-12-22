"""render.py PROJECT [--frames 0-300,455] [--sheet NAME.jpg] [--workers N]
Saves frames as pictures. Frames whose content did not change since last time are kept, so small edits are quick."""
import argparse,base64,hashlib,itertools,queue,socket,struct,tempfile,threading,time,urllib.request
from common import *
a=argparse.ArgumentParser();a.add_argument("proj");a.add_argument("--frames");a.add_argument("--sheet");a.add_argument("--workers",type=int,default=max(1,min(6,(os.cpu_count() or 4)//2)));A=a.parse_args()
proj=Path(A.proj).resolve();N=load(proj/"build.json")["frames"];out=proj/"frames";out.mkdir(exist_ok=True);idx=out/"index.json"
sel=range(N)
if A.frames: sel=sorted({f for p in A.frames.split(",") for f in(range(int(p.split("-")[0]),int(p.split("-")[1])+1) if "-" in p else [int(p)]) if 0<=f<N})
name=lambda f:out/f"f{f:05d}.png"
class Tab:   # a tiny client for Chrome's own remote control, so nothing extra has to be installed
    def __init__(s):
        s.dir=tempfile.TemporaryDirectory(prefix="reel-",ignore_cleanup_errors=True) if sys.version_info>=(3,10) else tempfile.TemporaryDirectory(prefix="reel-")
        s.p=subprocess.Popen([chrome(),"--headless=new","--hide-scrollbars","--allow-file-access-from-files","--disable-gpu","--no-first-run","--disable-background-timer-throttling","--disable-renderer-backgrounding","--remote-debugging-port=0",f"--user-data-dir={s.dir.name}","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        f=Path(s.dir.name)/"DevToolsActivePort";end=time.time()+30
        while not(f.exists() and "\n" in f.read_text()):
            if time.time()>end: raise RuntimeError("Chrome did not start")
            time.sleep(.1)
        port=int(f.read_text().split()[0]);j=json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json",timeout=10));u=next(x for x in j if x["type"]=="page")["webSocketDebuggerUrl"].split(str(port),1)[1]
        s.k=socket.create_connection(("127.0.0.1",port),timeout=40);s.k.sendall(f"GET {u} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        s.r=s.k.makefile("rb")
        while s.r.readline() not in(b"\r\n",b""): pass
        s.n=0;s.do("Emulation.setDeviceMetricsOverride",width=1080,height=1920,deviceScaleFactor=1,mobile=False);s.do("Page.navigate",url=(proj/"recap.html").as_uri());end=time.time()+20
        while s.do("Runtime.evaluate",expression="document.readyState==='complete'&&typeof show==='function'",returnByValue=True)["result"].get("value") is not True:
            if time.time()>end: raise RuntimeError("the page did not load")
            time.sleep(.05)
    def do(s,m,**p):
        s.n+=1;b=json.dumps({"id":s.n,"method":m,"params":p}).encode();k=os.urandom(4);l=len(b);s.k.sendall(b"\x81"+(bytes([128|l]) if l<126 else b"\xfe"+struct.pack(">H",l) if l<65536 else b"\xff"+struct.pack(">Q",l))+k+bytes(x^y for x,y in zip(b,itertools.cycle(k))))
        while True:
            d=json.loads(s.msg())
            if d.get("id")==s.n:
                if "error" in d: raise RuntimeError(d["error"]["message"])
                return d["result"]
    def msg(s):
        o=b""
        while True:
            h=s.r.read(2)
            if len(h)<2: raise RuntimeError("Chrome closed")
            l=h[1]&127;l=struct.unpack(">H",s.r.read(2))[0] if l==126 else struct.unpack(">Q",s.r.read(8))[0] if l==127 else l;b=s.r.read(l)
            if h[0]&15 in(0,1,2): o+=b
            if h[0]&128 and h[0]&15 in(0,1,2): return o
    def js(s,e):
        r=s.do("Runtime.evaluate",expression=e,awaitPromise=True,returnByValue=True)
        if "exceptionDetails" in r: raise RuntimeError(r["exceptionDetails"].get("exception",{}).get("description","page error")[:300])
        return r["result"].get("value")
    def close(s):
        try: s.p.kill();s.p.wait(10);s.k.close();s.dir.cleanup()
        except Exception: pass
style=hashlib.sha1((proj/"recap.html").read_bytes().split(b"</style>")[0]).hexdigest();stat={};old=load(idx) if idx.exists() else {};lock=threading.Lock();q=queue.Queue();[q.put((f,0)) for f in sel];done=[0,0];bad=[];t0=time.time()
def sign(html):
    h=hashlib.sha1((style+html).encode())
    for u in sorted(set(re.findall(r'src="(.*?)"',html))):
        if u not in stat:
            try: x=(proj/u).stat();stat[u]=f"{u}{x.st_size}{x.st_mtime_ns}"
            except OSError: stat[u]=u+"?"
        h.update(stat[u].encode())
    return h.hexdigest()
def work():
    tab=None
    while True:
        try: f,tr=q.get_nowait()
        except queue.Empty: break
        try:
            tab=tab or Tab();h=sign(tab.js(f"make({f})"))
            if old.get(str(f))==h and name(f).exists(): done[1]+=1;continue
            tab.js(f"show({f})");d=base64.b64decode(tab.do("Page.captureScreenshot",format="png")["data"]);tmp=name(f).with_suffix(".tmp");tmp.write_bytes(d);tmp.replace(name(f))
            with lock:
                old[str(f)]=h;done[0]+=1
                if done[0]%150==0: save(idx,old);print(f"{done[0]+done[1]}/{len(sel)} frames, {time.time()-t0:.0f} s",flush=True)
        except Exception as x:
            if tab: tab.close();tab=None
            if tr<2: q.put((f,tr+1))
            else: bad.append(f"{f}: {x}")
    if tab: tab.close()
T=[threading.Thread(target=work) for _ in range(min(A.workers,max(1,len(sel))))];[t.start() for t in T];[t.join() for t in T];save(idx,old)
print(f"made {done[0]}, unchanged {done[1]}, missing {len(bad)}, {time.time()-t0:.0f} s");[print("  ",b) for b in bad[:6]]
if A.sheet and sel:
    from PIL import Image,ImageDraw
    s=[f for f in sel if name(f).exists()];s=s[::max(1,-(-len(s)//28))];S=Image.new("RGB",(7*364,-(-len(s)//7)*644),"#222");d=ImageDraw.Draw(S)
    for i,f in enumerate(s): S.paste(Image.open(name(f)).convert("RGB").resize((360,640)),(i%7*364,i//7*644));d.text((i%7*364+6,i//7*644+4),str(f),fill="red")
    S.save(proj/A.sheet,quality=88);print(A.sheet)
sys.exit(bool(bad))
