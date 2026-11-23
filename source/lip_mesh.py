# Authored path landmarks from the selected opening studies. Units are pixels
# on the 2.75x audition camera. Retopologize them into a *single* native mesh.
import re
from scipy.interpolate import PchipInterpolator
def nums(path): return list(map(float,re.findall(r'[-+]?\d*\.?\d+',path)))
keys={
'smile':[
'M -14 -6 C -15 -7 -12 -6 -7 -5 C -2 -4 3 -4 7 -5 C 11 -6 14 -8 15 -8 C 15 -7 10 -4 4 -3.5 C -2 -2.8 -10 -4 -14 -6 Z',
'M -19 -7 C -19 -8 -14 -7 -8 -7 C -2 -7 4 -7 10 -8 C 15 -9 19 -11 20 -11 C 20 -7 13 -3 4 -2 C -3 -1 -15 -2 -19 -7 Z',
'M -24 -7 C -25 -11 -19 -11 -11 -11 C -4 -11 4 -10 12 -12 C 19 -14 24 -14 25 -12 C 25 -4 16 6 4 7 C -7 9 -20 1 -24 -7 Z'],
'question':[
'M -11 -6 C -10 -6.7 -6 -7 -1 -7.1 C 4 -7 8 -7.3 10 -7 C 11 -6 6 -5.8 1 -5.8 C -4 -5.7 -8 -5.6 -11 -6 Z',
'M -12 -5 C -12 -7.4 -8 -8.7 -2 -9 C 4 -9.4 10 -8.5 12 -6.3 C 13 -3.6 8 -1.9 2 -1.9 C -4 -1.7 -11 -2.5 -12 -5 Z',
'M -17 -3 C -17 -9 -11 -13 -2 -14 C 6 -14 15 -10 17 -6 C 19 0 15 7 5 8 C -4 10 -16 6 -17 -3 Z']}

mouth_keys={}
for family,filename in [('smile','laugh'),('question','ah')]:
 xml=Path('art',filename+'.svg').read_text()
 outer=re.search(r'<clipPath id="edge"><path d="([^"]+)"',xml)[1]
 mouth_keys[family]=PchipInterpolator([0,.23,.6,1],np.array([nums(k) for k in [*keys[family],outer]]),axis=0)
# UV vertices track both margins at every sampled vertical arc section. Cosine
# spacing gives the rounded lateral extremes enough triangles; guard columns keep
# a transparent apron for the painted rim and texture filtering.
mu=np.r_[-.045,.0005,(1-np.cos(np.arange(1,24)*np.pi/24))/2,.9995,1.045]
mv=np.array([-.12,0,.24,.52,.76,1,1.12])
def mouth_columns(coords):
 p=np.asarray(coords).reshape(-1,2);prev=p[0];chunks=[];t=np.linspace(0,1,241)[:,None]
 for i in range(1,len(p),3):
  a,b,e=p[i:i+3];chunks.append((1-t)**3*prev+3*(1-t)**2*t*a+3*(1-t)*t**2*b+t**3*e);prev=e
 poly=np.concatenate(chunks);l=poly[:,0].argmin();r=poly[:,0].argmax()
 walk=np.roll(poly,-l,axis=0);r=(r-l)%len(poly)
 upper=walk[:r+1];lower=np.concatenate((walk[r:],[walk[0]]))[::-1]
 def y_at(edge,x):
  ii=np.argsort(edge[:,0]);return np.interp(x,edge[ii,0],edge[ii,1])
 width=walk[r,0]-walk[0,0];x=walk[0,0]+mu*width
 a=y_at(upper,x);b=y_at(lower,x);ctr=(a+b)/2;h=np.maximum(np.abs(a-b),.45)
 # Padding deliberately remains unsquashed even for an almost closed lip.
 ys=np.array([ctr+(v-.5)*h+(-1.4 if v<0 else 1.4 if v>1 else 0) for v in mv])
 return np.stack([np.broadcast_to(x,ys.shape),ys],axis=2).reshape(-1,2)
from functools import lru_cache
@lru_cache(None)
def mouth_grid(opening,bend):
 sg=mouth_columns(mouth_keys['smile'](opening)); qg=mouth_columns(mouth_keys['question'](opening))
 mix=.5+.5*bend
 # Convert oriented audition-camera drawings to native mouth space.
 # Measured at the two original study faces against their mouthless plates.
 raw=(qg+(sg-qg)*mix)*[1.012+.020*mix,1.006+.015*mix]
 return raw/2.75 + [MCX-.47,MCY+1.11+.43*mix]
def set_mouth_mesh(mesh):
 canonical=mouth_columns(mouth_keys['smile'](1.))
 mesh['uvs']=np.round((canonical+[45,40])/[90,80],7).ravel().tolist()
 base=mouth_grid(0.,0.);mesh['verts']=(base-[338,513]).ravel().tolist()
 return base.tolist()
