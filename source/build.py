import numpy as np,cv2,glob,json,struct,math,gzip,base64
from PIL import Image
from pathlib import Path
from io import BytesIO
def src(p):return Path('art')/{'79340826':'front.png','34f9cec8':'tail.png'}[p]
im=np.array(Image.open(src('79340826')).convert('RGB'))[:,:573].copy()
dist=np.max(abs(im.astype(float)-[235,229,231]),axis=2)
a=np.clip((dist-5)/10,0,1)
_,lab,stats,_=cv2.connectedComponentsWithStats((a>.18).astype('uint8')); a[lab!=1+stats[1:,4].argmax()]=0
# Retain pale interior highlights unless they communicate with sizeable background regions.
_,lb,st,_=cv2.connectedComponentsWithStats((a<.9).astype('uint8'))
for i in range(1,len(st)):
 if st[i,4]<45:a[lb==i]=1
body=np.dstack((im,(a*255).astype('uint8')))
exec(Path('matte.py').read_text());decontaminate(body,im)
layers=[]; textures=[]; params=['Head tilt','Breath','Hair sway','Ear flick','Blink','Tail sweep','L ends','R ends','Tail curl','L arm','R arm','L wrist','R wrist','Fringe','Cheeks','Gaze X','Gaze Y','Coat','Pocket lift','Ribbon flick','Head yaw','Head pitch']
def clip(x):return min(1,max(0,x))
def delta(name,x,y,part):
 if name in ('Head tilt','Head yaw','Head pitch'):return head_delta(name,x,y,'Face paint' if part in ('Brows L','Brows R','Mouth aperture') else part)
 if part.startswith(('Fringe','Cheek')):
  if name=='Fringe' and part.startswith('Fringe'):
   k=clip((y-111)/96)**1.7;return (k*{'Fringe L':-3.6,'Fringe R':4.1,'Fringe center':2.2}[part],-1.5*k)
  if name=='Cheeks' and part.startswith('Cheek'):
   k=clip((y-158)/116)**1.9;return ((-1 if part.endswith('L') else 1)*5*k,-1.5*k)
 if part.endswith(' iris'):
  if name=='Gaze X':return (4.7,0)
  if name=='Gaze Y':return (0,2.8)
 if part in ('L hem return','R hem return'):part=part[0]+' hem'
 if part in ('L hem','R hem','Pocket','Ribbon','Ring'):
  k=clip((y-447)/202)**1.55
  if name=='Coat':return ((-1 if part=='L hem' else 1)*10*k,-2.5*k)
  if part in ('Pocket','Ribbon','Ring') and name=='Pocket lift':
   k=clip((y-491)/108);return (-4.5*k,-2*k)
  if part=='Ribbon' and name=='Ribbon flick':
   k=clip((y-541)/37);return (12*k,-2*k)

 if part=='Fox brush':
  # Two overlapping bend fields, a pinned hip and a flexible distal joint.
  w=clip((x-363)/155); w=w*w*(3-2*w)
  f=clip((599-y)/132)*clip((x-482)/84);f=f*f*(3-2*f)
  if name=='Tail sweep':return (-(y-637)*.12*w,(x-397)*.12*w)
  if name=='Tail curl':return (-(y-563)*.17*f,(x-561)*.17*f)
  return (0,0)
 hh=clip((335-y)/65); b=clip((850-y)/480)
 if name=='Head tilt':return (-(y-276)*.052*hh,(x-326)*.052*hh)
 if name=='Breath':return ((x-326)*.012*b,-4*b)
 if name=='Ear flick' and part in ('Ear L','Ear R') and y<105:return (math.tanh((x-326)/32)*3.8*clip((91-y)/77)**1.6,1.5*clip((91-y)/77)**1.6)
 if ' lock ' in part:
  t=clip((y-257)/283); sign=1 if part.startswith('L') else -1
  k=1.0 if 'Main' in part else (.74 if 'Under' in part else 1.22)
  if name=='Hair sway':return (k*(8*math.sin(math.pi*t*.91)*t+5*t*t),-sign*2*t)
  if name==part[0]+' ends':return (k*12*t**2.7,sign*2.6*t**2)
 if name=='Blink' and part.startswith('Eye'):return blink_delta(x,y,part)
 return (0,0)
def add(name,arr,box,xs,ys):
 x0,y0,w,h=box;pts=[(x,y) for y in ys for x in xs];N=len(xs);idx=[]
 for i in range(len(ys)-1):
  for j in range(N-1):
   p=i*N+j;idx.extend([p,p+1,p+N,p+N,p+1,p+N+1])
 u=BytesIO();Image.fromarray(arr).save(u,format='PNG');textures.append(u.getvalue())
 layers.append((name,pts,dict(verts=[v for x,y in pts for v in (x-338,y-513)],uvs=[round(v,6) for x,y in pts for v in ((x-x0)/w,(y-y0)/h)],indices=idx,origin=[0,0])))
tail=Image.open(src('34f9cec8')).convert('RGBA'); bb=tail.getchannel('A').point(lambda v:255 if v>28 else 0).getbbox();tail=tail.crop(bb).resize((321,282),Image.Resampling.LANCZOS)
tailarr=np.array(tail);tailarr[:,:,:3]=cv2.bilateralFilter(np.ascontiguousarray(tailarr[:,:,:3]),7,21,5)
add('Fox brush',tailarr,(325,405,321,282),np.linspace(325,646,24).tolist(),np.linspace(405,687,23).tolist())
eyes=[]
for side,(x0,x1) in enumerate([(268,312),(340,385)]):
 mask=np.zeros(a.shape,'uint8')
 pts=[(270,203),(276,195),(283,191),(294,188),(303,191),(309,197),(310,206),(307,217),(300,222),(286,222),(277,217)]
 if side:pts=[(651-x,y-1) for x,y in pts]
 cv2.fillPoly(mask,[np.array(pts,'int32')],255);mask=cv2.dilate(mask,np.ones((3,3),'uint8'));y0,y1=185,225
 tex=body[y0:y1,x0:x1].copy();tex[:,:,3]=mask[y0:y1,x0:x1]
 # Diffuse cheek colour under the lid instead of sampling the dark lash or fringe.
 for yy,xx in zip(*np.where(mask>0)):
  body[yy,xx,:3]=im[228,min(370,max(283,xx))]
 # Closed lash is painted on backing and covered by the open eye.
 lash=[(280,212),(284,215),(290,216),(297,216),(303,214)]
 if side:lash=[(651-x,y-1) for x,y in lash]
 cv2.polylines(body,[np.array(lash,'int32')],False,(114,63,66,255),2,cv2.LINE_AA)
 eyes.append((('Eye L','Eye R')[side],tex,(x0,y0,x1-x0,y1-y0),[x0,x1],[y0,y1]))
exec(Path('plates.py').read_text());exec(Path('atelier.py').read_text());exec(Path('headrig.py').read_text());exec(Path('turn_keys.py').read_text());setup_plates()
# Replace the squared V2 erasure at each long-lock/collar junction with original crown overlap.
for y in range(248,270):
 for x in list(range(224,260))+list(range(389,425)):
  wt=clip((270-y)/12)
  body[y,x]=np.round(body[y,x]*(1-wt)+np.array([*im[y,x],round(a[y,x]*255)])*wt)
exec(Path('gesture.py').read_text());arms=gesture_parts();clean_coat();exec(Path("hem_art.py").read_text());garb=hem_plates(garments());head,roots=separate_head();exec(Path("collar_paint.py").read_text());paint_collar();exec(Path("ownership.py").read_text());under,hair=new_parts(head);exec(Path("fringe_ink.py").read_text());hair=refine_fringe(hair);exec(Path("face_art.py").read_text());under,eyesOut=refine_face(under,split_eyes(eyes))
exec(Path('trouser_paint.py').read_text());paint_inseams(body)
Image.fromarray(body).save('plate.png')
exec(Path('expression_art.py').read_text());under=expression_parts(under);hair=expression_clean_hair(hair)
for q in hem_returns():add(*q)
add('Front silhouette',body,(0,0,573,1024),list(range(0,573,16))+[573],list(range(0,1024,16))+[1024])
exec(Path("material.py").read_text())
for q in garb:add(*refine_material(q))
for q in arms:add(*q)
for side in range(2):
 for kind in ['Under','Wisp','Main']:add(*refine_material(strand(side,kind)))
for q in roots:add(*q)
for q in under:
 add(*q)
 if q[0]==EXPR_MOUTH:
  n,pts,mesh=layers[-1];layers[-1]=(n,set_mouth_mesh(mesh),mesh)
for e in eyesOut:add(*e)
for q in hair:add(*q)
tf=dict(trans=[0,0,0],rot=[0,0,0],scale=[1,1])
def node(i,n,t,z):return dict(uuid=i,name=n,type=t,enabled=True,zsort=z,transform=tf,lockToRoot=False)
root=node(1,'Root','Node',0);root['children']=[];pp=[]
for i,p in enumerate(params):
 if p=='Head pitch':continue
 one=p=='Blink';pp.append(dict(uuid=100+i,name=p,is_vec2=False,min=[0 if one else -1,0],max=[1,1],defaults=[0,0],axis_points=[[0,.96,.99,1] if one else [0,.5,1],[0]],bindings=[]))
for i,(n,pts,mesh) in enumerate(layers):
 owner='Face paint' if n in EXPR_OWNERS else n
 if facial_surface(owner):
  verts=mesh['verts']
  for k,(x,y) in enumerate(pts):verts[2*k+1]+=short_rest(x,y,owner)
 nd=node(i+2,n,'Part',-i);nd.update(mesh=mesh,textures=[i],blend_mode='Normal',tint=[1,1,1],screenTint=[0,0,0],mask_threshold=.5,opacity=1);root['children'].append(nd)
 for p in pp:
  name=p['name']; side=n[:1]; isarm=n[2:] in ('Sleeve','Cuff','Glove') and name==side+' arm'; iswrist=n[2:]=='Glove' and name==side+' wrist'
  if n.endswith(' iris'):nd['masks']=[dict(source=i+1,mode='Mask')]
  if name=='Blink' and (n.endswith(' iris') or n.endswith(' white')):
   # At full closure, no part of the eye aperture is a legal light source.
   # This applies in INP as well as HTML; the lid artwork remains visible.
   p['bindings'].append(dict(node=i+2,param_name='opacity',values=[[1],[1],[1],[0]],isSet=[[True]]*4,interpolate_mode='Nearest'))
  if name=='Head yaw':
   # Keep prior yaw UUID and native X semantics. Pitch is the Y component
   # of this same Inochi parameter, so corners can have their own keyed art.
   ks=[-1,0,1];hs=[-1,-.5,0,.5,1]
   p.update(is_vec2=True,min=[-1,-1],max=[1,1],axis_points=[[0,.25,.5,.75,1],[0,.5,1]])
   if facial_surface(owner):
    g=[[[skull_key(x,y,owner,h,v) for x,y in pts] for v in ks] for h in hs]
    p['bindings'].append(dict(node=i+2,param_name='deform',values=g,isSet=[[True]*3 for h in hs],interpolate_mode='Linear'))
   continue
  if n in ('Ear L','Ear R') and name=='Breath':
   x,y=(264,119) if n=='Ear L' else (391,119)
   d=delta(name,x,y,'Scalp')
   for dim,field in enumerate(('transform.t.x','transform.t.y')):
    p['bindings'].append(dict(node=i+2,param_name=field,values=[[round(s*d[dim],5)] for s in (-1,0,1)],isSet=[[True]]*3,interpolate_mode='Linear'))
   continue
  if n in gesture_hand_names:continue
  if n in gesture_names and name==side+' arm':
   ks=[i/16 for i in range(-16,17)]
   p.update(is_vec2=True,min=[-1,-1],max=[1,1],axis_points=[[(s+1)/2 for s in ks],[0,.5,1]])
   values=[[[[round(float(d),4) for d in gesture_delta(n,x,y,ak,wk)] for x,y in pts] for wk in (-1,0,1)] for ak in ks]
   p['bindings'].append(dict(node=i+2,param_name='deform',values=values,isSet=[[True]*3 for s in ks],interpolate_mode='Linear'))
   if n.endswith('Elbow pleat'):
    p['bindings'].append(dict(node=i+2,param_name='opacity',values=[[round(elbow_pleat_opacity(ak),4)]*3 for ak in ks],isSet=[[True]*3 for a in ks],interpolate_mode='Linear'))
   continue
  else:
   d=[[round(float(t),4) for t in delta(name,x,y,n)] for x,y in pts]
   if not any(v!=[0,0] for v in d):continue
   ks=[0,.96,.99,1] if name=='Blink' else [-1,0,1];values=[[[[s*x,s*y] for x,y in d]] for s in ks]
  p['bindings'].append(dict(node=i+2,param_name='deform',values=values,isSet=[[True] for s in ks],interpolate_mode='Linear'))
# Head roll belongs to exactly one joint; there is no weight ramp along the hair.
expression_bind(root,pp,layers)
pivot=node(700,'Head pivot','Node',0);pivot['transform']=dict(trans=[-12,-253,0],rot=[0,0,0],scale=[1,1])
pivot['children']=[]
for nd in root['children'][:]:
 if nd['name'].startswith(('L lock','R lock','L nape','R nape','Ear ','Rear bob','Scalp','Face paint','Brows','Mouth aperture','Eye ','Fringe','Cheek','Outer')):
  root['children'].remove(nd);pivot['children'].append(nd)
  v=nd['mesh']['verts'];nd['mesh']['verts']=[x+(12 if i%2==0 else 253) for i,x in enumerate(v)]
# Projected jaw from the selected study-6. Apply AFTER attaching local
# vertices to the pivot, matching the audition; brow/iris and ear placement
# remain byte-identical to v12. No new deformer can stretch the face at pitch.
for nd in pivot['children']:
 n=nd['name']
 if n.startswith(('Ear ','Eye ','Brows')):continue
 vs=nd['mesh']['verts']
 for i in range(0,len(vs),2):
  x,y=vs[i]+326,vs[i+1]+260
  smooth=lambda t: clip(t)**2*(3-2*clip(t))
  weight=math.exp(-((x-326)/77)**4)*smooth((y-220)/40)*(1-smooth((y-273)/24))
  vs[i+1]+=6*(.4 if n.startswith('Mouth aperture') else weight)
root['children'].append(pivot)
pp[0]['bindings']=[dict(node=700,param_name='transform.r.z',values=[[-.105],[0],[.105]],isSet=[[True],[True],[True]],interpolate_mode='Linear')]
# Secondary hand surface in wrist-local coordinates: lift, wrist deviation,
# longitudinal hand turn and fan of the fingers are distinct controls.
from pathlib import Path
exec(Path('wrist_rig.py').read_text())
exec(Path('lift_route.py').read_text())
j=dict(meta=dict(name='Peach 13 / Front',version='1.0.0',rigger='marko-bot',preservePixels=False,thumbnailId=4294967295),physics=dict(pixelsPerMeter=1000,gravity=9.8),nodes=root,param=[p for p in pp if p['name'] not in ('L wrist','R wrist')],automation=[])
pack=lambda n:struct.pack('>I',n)
raw=json.dumps(j,separators=(',',':')).encode();inp=b'TRNSRTS\0'+pack(len(raw))+raw+b'TEX_SECT'+pack(len(textures))+b''.join(pack(len(t))+b'\0'+t for t in textures)
Path('peach.inp').write_bytes(inp); Path('preview.html').write_text(Path('template.html').read_text().replace('EXPRESSION_SCRIPT',Path('expression_ui.js').read_text()).replace('PAYLOAD_HERE',base64.b64encode(gzip.compress(inp,mtime=0)).decode()))
