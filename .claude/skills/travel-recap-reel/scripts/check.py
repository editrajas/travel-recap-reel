"""Checks that this computer has everything the reel needs."""
import importlib.util as u,shutil,sys,os
from common import chrome
bad=[]
def line(ok,n,fix=""):
    print(("ok       " if ok else "MISSING  ")+n+("" if ok else "  ->  "+fix))
    if not ok: bad.append(n)
line(sys.version_info>=(3,9),"Python 3.9+","install a newer Python")
for m,p in(("PIL","pillow"),("numpy","numpy"),("scipy","scipy"),("librosa","librosa")): line(u.find_spec(m) is not None,p,f"pip install {p}")
for t in("ffmpeg","ffprobe"): line(bool(os.environ.get(t.upper()) or shutil.which(t)),t,"install ffmpeg, or set FFMPEG and FFPROBE to their full paths")
line(bool(chrome()),"Chrome, Edge or Chromium","install one, or set CHROME to its full path")
if u.find_spec("pillow_heif") is None: print("note     pillow-heif is not installed: only needed for iPhone .HEIC photos")
print("READY" if not bad else f"{len(bad)} thing(s) missing");sys.exit(bool(bad))
