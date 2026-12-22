import json,os,shutil,subprocess,sys,re
from pathlib import Path
try: sys.stdout.reconfigure(encoding="utf-8",errors="replace")
except Exception: pass
def tool(n):
    p=os.environ.get(n.upper()) or shutil.which(n)
    if not p: sys.exit(f"{n} not found. Run check.py, or set the {n.upper()} environment variable to its full path.")
    return p
def chrome():
    c=[os.environ.get("CHROME")]
    if sys.platform=="win32":
        for b in ("PROGRAMFILES","PROGRAMFILES(X86)","LOCALAPPDATA"):
            r=os.environ.get(b,"");c+=[r+"/Google/Chrome/Application/chrome.exe",r+"/Microsoft/Edge/Application/msedge.exe",r+"/Chromium/Application/chrome.exe"]
    elif sys.platform=="darwin": c+=["/Applications/"+a for a in("Google Chrome.app/Contents/MacOS/Google Chrome","Chromium.app/Contents/MacOS/Chromium","Microsoft Edge.app/Contents/MacOS/Microsoft Edge")]
    else: c+=[shutil.which(n) for n in("google-chrome","google-chrome-stable","chromium","chromium-browser","microsoft-edge")]
    return next((x for x in c if x and Path(x).exists()),None)
def run(a,**k):
    r=subprocess.run([str(x) for x in a],capture_output=True,text=True,encoding="utf-8",errors="replace",**k)
    if r.returncode: raise RuntimeError(f"{Path(str(a[0])).name} failed: {r.stderr[-900:]}")
    return r
def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def save(p,d): Path(p).write_text(json.dumps(d,indent=1,ensure_ascii=False),encoding="utf-8")
def library(proj): return {e["id"]:e for e in load(Path(proj)/"library.json")}
def open_image(p):
    from PIL import Image,ImageOps
    if str(p).lower().endswith((".heic",".heif")):
        import pillow_heif;pillow_heif.register_heif_opener()
    return ImageOps.exif_transpose(Image.open(p)).convert("RGB")
def tonemap(hdr):
    return "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p," if hdr else ""
def frame_at(e,t):
    """one still from a video, as an RGB image"""
    import io;from PIL import Image
    r=subprocess.run([tool("ffmpeg"),"-v","error","-ss",str(t),"-i",e["src"],"-frames:v","1","-vf",tonemap(e.get("hdr"))+"scale=min(1920\\,iw):-2","-f","image2pipe","-c:v","png","-"],capture_output=True)
    if r.returncode or not r.stdout: raise RuntimeError(f"no picture at {t}s in {e['id']}: {r.stderr[-300:]}")
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")
