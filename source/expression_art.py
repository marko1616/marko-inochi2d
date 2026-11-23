"""Editable face expressions. Mouth art is painted at its open extent, closed
by a shape key, not by leaving the original lip baked on the face below it."""
EXPR_BROWS=('Brows L','Brows R')
EXPR_MOUTH='Mouth aperture'
EXPR_OWNERS=(*EXPR_BROWS,EXPR_MOUTH)
MCX,MCY=327.3,240.6

exec(Path('lip_mesh.py').read_text())

def expression_parts(parts):
 out=[]
 for q in parts:
  n,t,box,xs,ys=q
  if n=='Face paint':
   # Remove only mouth pigment. Continue the cheek vertically from the rows
   # either side; feather well outside the visible lip, and retain the nose.
   t=t.copy()
   x,y,w,h=box; Y,X=np.mgrid[y:y+h,x:x+w]
   wt=(np.clip((15.-np.abs(X-MCX))/5.,0.,1.)*
       np.clip((6.-np.abs(Y-MCY))/2.,0.,1.))
   k=np.clip((Y-234.)/13.,0.,1.)[...,None]
   back=(1.-k)*t[234-y:235-y,:,:3]+k*t[247-y:248-y,:,:3]
   t[:,:,:3]=np.rint(t[:,:,:3]*(1.-wt[...,None])+back*wt[...,None]).astype('uint8')
   out.append((n,t,box,xs,ys));continue
  if n!='Brows and closed lids':
   out.append(q);continue
  # These are the original traced brow pixels from the last face pass, without
  # skin or lash pigment. Splitting the transparent space preserves silhouette.
  bx,by,bw,bh=box
  for j,(x,r) in enumerate(((272,310),(342,380))):
   y,b=172,188
   out.append(sprite(EXPR_BROWS[j],t[y-by:b-by,x-bx:r-bx].copy(),(x,y,r-x,b-y),9,5))
  # Use one tooth-free, continuously shaped aperture. UVs are bound to
  # the authored full-smile material and never swap under yaw or opening.
  xml=Path('art/laugh.svg').read_text()
  tex=np.asarray(Image.open(BytesIO(resvg_py.svg_to_bytes(svg_string=xml))).convert('RGBA'))
  out.append(sprite(EXPR_MOUTH,tex,(310,225,34,30),len(mu),len(mv)))
 return out

def expression_bind(root,pp,layers):
 # Called *before* the head node is formed. The normal rig has already
 # attached face motion fields to the neutral vertices, not the open atlas.
 for j,n in enumerate(EXPR_BROWS):
  node0=next(ch for ch in root['children'] if ch['name']==n)
  pts=next(p for nm,p,m in layers if nm==n)
  cx=(291,360)[j]
  def brow_y(x,a):
   # Inner corners rotate more than the tail. Higher brows are inquisitive;
   # lowering gathers the inner corner rather than translating a pasted strip.
   inner=np.clip(.5+(1 if j==0 else -1)*(x-cx)/29.,0.,1.)
   return round(float(-a*(2.4+5.1*inner) + .45*abs(a)*((x-cx)/17.)**2),5)
  bind=dict(node=node0['uuid'],param_name='deform',values=[[[[0,brow_y(x,v)] for x,y in pts]] for v in (-1,0,1)],isSet=[[True]]*3,interpolate_mode='Linear')
  pp.append(dict(uuid=140+j,name=n+' expression',is_vec2=False,min=[-1,0],max=[1,1],defaults=[0,0],axis_points=[[0,.5,1],[0]],bindings=[bind]))
 node0=next(ch for ch in root['children'] if ch['name']==EXPR_MOUTH)
 base=mouth_grid(0.,0.)
 ks=[0.,.1,.23,.4,.6,.8,1.]
 vals=[[(mouth_grid(o,b)-base).round(6).tolist() for b in (-1,0,1)] for o in ks]
 binding=dict(node=node0['uuid'],param_name='deform',values=vals,isSet=[[True]*3 for o in ks],interpolate_mode='Linear')
 pp.append(dict(uuid=142,name='Mouth shape',is_vec2=True,min=[0,-1],max=[1,1],defaults=[0,0],axis_points=[ks,[0,.5,1]],bindings=[binding]))

def expression_clean_hair(parts):
 """The original antialiased RIGHT brow is deliberately painted through the
 translucent bang in the flat illustration. Erase that *pigment*, not the
 hair silhouette. Borrow from either side along each local strand tangent."""
 result=[]
 for q in parts:
  n,t,(x,y,w,h),xs,ys=q
  if not n.startswith(('Fringe','Cheek','Outer')) or x+w<=343 or x>=380:
   result.append(q);continue
  yy,xx=np.mgrid[y:y+h,x:x+w];X=xx.astype('float32');Y=yy.astype('float32')
  line=np.interp(X,[342,345,349,354,359,363,367,371,376,380],[175.4,172.4,170.6,169.7,169.5,170.0,171.5,173.7,177.1,179.5])
  weight=np.clip((2.75-np.abs(Y-line))/1.4,0,1)*np.clip((X-342)/5,0,1)*np.clip((380-X)/6,0,1)
  tangent=np.interp(X,[342,349,351,356,359,363,370,380],[-.23,-.07,.36,.43,.24,.44,.46,.32])
  if not np.any(weight>0):result.append(q);continue
  # Sample source art instead of transparent padding within the hair sprite.
  up=cv2.remap(im,(X-3.65*tangent).astype('float32'),Y-3.65,cv2.INTER_LINEAR)
  dn=cv2.remap(im,(X+3.65*tangent).astype('float32'),Y+3.65,cv2.INTER_LINEAR)
  w3=weight[...,None];tex=t.copy();tex[:,:,:3]=np.rint(t[:,:,:3]*(1-w3)+(up.astype(float)+dn.astype(float))*(.5*w3)).astype('uint8')
  result.append((n,tex,(x,y,w,h),xs,ys))
 return result
