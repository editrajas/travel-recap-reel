"""beats.py SONG PROJECT [--start SEC | --hook SEC] [--bpm N]
Finds the tempo and the full parts of the song. --hook is the second where the famous line starts: the big title then lands on it."""
import argparse,numpy as np,librosa
from common import *
a=argparse.ArgumentParser();a.add_argument("song");a.add_argument("proj");a.add_argument("--start",type=float);a.add_argument("--hook",type=float);a.add_argument("--bpm",type=float);A=a.parse_args()
SR,HOP=22050,256;wav=Path(A.proj)/"music";wav.mkdir(parents=True,exist_ok=True);wav=wav/"song.wav"
run([tool("ffmpeg"),"-v","error","-y","-i",A.song,"-vn","-ac","2","-ar","48000",wav])
y,_=librosa.load(wav,sr=SR,mono=True);S=np.abs(librosa.stft(y,n_fft=1024,hop_length=HOP));fr=SR/HOP
on=librosa.onset.onset_strength(S=librosa.power_to_db(librosa.feature.melspectrogram(S=S**2,sr=SR),ref=np.max),sr=SR,hop_length=HOP);on=on-on.mean();t=np.arange(len(on))/fr
low=np.maximum(0,np.diff(np.log1p(50*S[1:7]),axis=1,prepend=0)).sum(0);dur=len(y)/SR
# tempo: how well the hits repeat after 1, 2, 3 and 4 beats. 3/2, 4/3 and 5/4 misreadings fail the longer checks
n=len(on);ac=np.fft.irfft(np.abs(np.fft.rfft(on,2*n))**2)[:n];ac/=ac[0]
lag=lambda s:np.interp(s*fr,np.arange(n),ac);bp=np.arange(80,170,.1);sc=np.array([sum(w*lag(60/b*m) for m,w in((1,1),(2,1),(3,.5),(4,1.2),(8,.8))) for b in bp])
C=[]
for i in np.argsort(-sc):
    if all(abs(bp[i]-c)>4 for c in C): C.append(float(bp[i]))
    if len(C)==3: break
def fine(b,lo,hi):
    r=np.arange(b*.99,b*1.01,.01);m=(t>=lo)&(t<hi);v=[np.sum(on[m]*np.exp(-2j*np.pi*t[m]*x/60)) for x in r];i=int(np.argmax(np.abs(v)));return r[i],v[i]
base=A.bpm or C[0];bpm,z=fine(base,0,dur)
if A.bpm and abs(A.bpm-round(bpm,1))<.05: bpm=A.bpm
if abs(bpm-round(bpm))<.03: bpm=float(round(bpm))
T=60/bpm;phase=lambda lo,hi:(-np.angle(np.sum(on[(t>=lo)&(t<hi)]*np.exp(-2j*np.pi*t[(t>=lo)&(t<hi)]*bpm/60)))/(2*np.pi)*T)
off=phase(0,dur)%T
# drums on the off-beat can pull the phase half a beat away: the beat is where the low drum lands, then settle on its exact peak
fine_t=np.arange(0,dur-.1,.004);mixd=np.interp(fine_t,t,low/low.max()+.35*np.maximum(on,0)/on.max());bins=max(20,int(T/.006));fold=np.bincount(((fine_t%T)/T*bins).astype(int)%bins,mixd,bins);k_=np.exp(-.5*(np.arange(-6,7)/2.2)**2);fold=np.convolve(np.pad(fold,6,mode="wrap"),k_/k_.sum(),"valid")
near=lambda o:max((((o/T*bins+d)%bins) for d in np.arange(-bins//5,bins//5+1)),key=lambda q:fold[int(q)%bins]);peak=max((near(off),near(off+T/2)),key=lambda q:fold[int(q)%bins]);new=(int(peak)%bins+.5)/bins*T;shift=new-off;off=new%T;K=8;dr=[((phase(dur*i/K,dur*(i+1)/K)+shift-off+T/2)%T-T/2)*1000 for i in range(K)];steady=np.mean(np.abs(dr)<45)>=.75
if steady: beats=np.arange(off,dur,T)
else:
    _,b=librosa.beat.beat_track(onset_envelope=on+on.min()*-1,sr=SR,hop_length=HOP,start_bpm=base,tightness=200,units="time");b=np.asarray(b,float);beats=np.convolve(np.pad(b,2,mode="reflect",reflect_type="odd"),np.ones(5)/5,"valid") if len(b)>8 else np.arange(off,dur,T)
hit=np.array([low[int(max(0,(b-.05)*fr)):int((b+.09)*fr)+1].max(initial=0) for b in beats]);bar=int(np.argmax([hit[i::4].mean() for i in range(4)]))
rms=librosa.feature.rms(y=y,frame_length=4096,hop_length=HOP)[0];rms=np.interp(beats,np.arange(len(rms))/fr,rms)
print(f"tempo {bpm:.2f} BPM ({'steady' if steady else 'moves around: cuts follow the played beats'}), other readings: {', '.join(f'{c:.0f}' for c in C[1:])}; song {dur:.0f} s")
W=max(16,int(45/T));bars=[i for i in range(bar,len(beats)-W,4)];cand=sorted(bars,key=lambda i:-rms[i:i+W].mean());out=[]
for i in cand:
    if all(abs(beats[i]-beats[j])>12 for j in out): out.append(i)
    if len(out)==4: break
print("fullest 45 s stretches start at:",", ".join(f"{beats[i]:.1f} s" for i in out))
want=A.start
if A.hook is not None: want=beats[int(np.argmin(np.abs(beats-A.hook)))]-8*T
if want is None: print("Ask which line of the song is the famous one, then run again with --hook SECOND (or --start SECOND).");sys.exit()
near=range(len(beats)) if A.hook is not None else [i for i in range(bar,len(beats),4)]
i0=min((i for i in near if beats[i]>=.3),key=lambda i:abs(beats[i]-want))
use=beats[i0:];start=float(use[0]-.3)
save(Path(A.proj)/"beats.json",{"song":str(Path(A.song).resolve()),"bpm":round(float(bpm),2),"steady":bool(steady),"start":round(start,4),"beats":[round(float(b-start)*30,3) for b in use]})
print(f"music starts at {start:.2f} s, first beat 0.3 s later, title lands at {use[8]:.2f} s of the song, room for {(dur-start):.0f} s")
