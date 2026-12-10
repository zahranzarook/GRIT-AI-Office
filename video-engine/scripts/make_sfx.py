"""Synthesises the sound-effect pack (click, keytap, tick, whoosh, swoosh, riser, hit, pop) into public/sfx/*.wav. No downloads needed."""
import os
os.makedirs("public/sfx", exist_ok=True)
import numpy as np, soundfile as sf, json
from scipy import signal
SR=44100; rng=np.random.default_rng(7)
def t(d): return np.arange(int(d*SR))/SR
def env(n,a=0.002,r=0.05):
    e=np.ones(n); na=int(a*SR); nr=int(r*SR)
    if na>0: e[:na]=np.linspace(0,1,na)
    if nr>0: e[-nr:]*=np.linspace(1,0,nr)
    return e
def bp(x,lo,hi,order=2):
    sos=signal.butter(order,[lo,hi],btype='band',fs=SR,output='sos'); return signal.sosfilt(sos,x)
def hp(x,f): return signal.sosfilt(signal.butter(2,f,btype='high',fs=SR,output='sos'),x)
def lp(x,f): return signal.sosfilt(signal.butter(2,f,btype='low',fs=SR,output='sos'),x)
def norm(x,p=0.9): return (x/np.max(np.abs(x))*p).astype(np.float32)
out={}
# click: crisp mouse click
x=t(0.09); n=rng.standard_normal(len(x))
c=hp(n,2500)*np.exp(-x*220)+0.6*np.sin(2*np.pi*1900*x)*np.exp(-x*140)
c2=np.zeros_like(x); k=int(0.045*SR); c2[k:]=(hp(rng.standard_normal(len(x)-k),1800)*np.exp(-x[:len(x)-k]*260))*0.5
out['click']=norm(c+c2)
# keytap: softer, lower
x=t(0.07); n=rng.standard_normal(len(x))
out['keytap']=norm(bp(n,700,3500)*np.exp(-x*200)+0.7*np.sin(2*np.pi*240*x)*np.exp(-x*120))
# tick: light UI tick
x=t(0.08); out['tick']=norm((np.sin(2*np.pi*2600*x)+0.4*np.sin(2*np.pi*5200*x))*np.exp(-x*90)*env(len(x),0.0005,0.01))
# whoosh 0.45s airy
d=0.45; x=t(d); n=rng.standard_normal(len(x)); a=np.zeros_like(n); 
for i,(lo,hi) in enumerate([(300,1200),(900,3600),(2400,8000)]):
    sh=np.sin(np.pi*np.clip((x/d)*(1.0+0.15*i),0,1))**2; a+=bp(n,lo,hi)*sh*(1.0/(1+i*0.4))
out['whoosh']=norm(a*env(len(x),0.06,0.15))
# swoosh 0.3 brighter
d=0.3; x=t(d); n=rng.standard_normal(len(x)); sh=np.sin(np.pi*x/d)**1.5
out['swoosh']=norm(bp(n,1800,9000)*sh*env(len(x),0.03,0.08))
# riser 1.5s, ends exactly at the end (hard stop on reveal frame)
d=1.5; x=t(d); n=rng.standard_normal(len(x)); f=300+3800*(x/d)**2; ph=2*np.pi*np.cumsum(f)/SR
r=bp(n,500,6000)*(x/d)**2*0.8+0.35*np.sin(ph)*(x/d)**2
out['riser']=norm(r*env(len(x),0.05,0.004))
# hit: low boom
d=0.9; x=t(d); f=45+60*np.exp(-x*14); ph=2*np.pi*np.cumsum(f)/SR
h=np.sin(ph)*np.exp(-x*5)+0.4*lp(rng.standard_normal(len(x)),800)*np.exp(-x*18)
out['hit']=norm(h*env(len(x),0.001,0.1))
# pop: clean chime
d=0.6; x=t(d); p=np.sin(2*np.pi*(660+500*np.exp(-x*60))*x)*np.exp(-x*30)
ch=(np.sin(2*np.pi*1046*x)+0.5*np.sin(2*np.pi*1568*x)+0.25*np.sin(2*np.pi*2093*x))*np.exp(-x*7)*0.6
out['pop']=norm((p*0.7+ch)*env(len(x),0.002,0.05))
meta={}
for k,v in out.items():
    sf.write(f'public/sfx/{k}.wav',v,SR); meta[k]=round(len(v)/SR,3)
json.dump(meta,open('public/sfx/lengths.json','w'))
print(meta)
