"""Editable face expressions. Mouth art is painted at its open extent, closed
by a shape key, not by leaving the original lip baked on the face below it."""
EXPR_BROWS=('Brows L','Brows R')
EXPR_MOUTH='Mouth aperture'
EXPR_OWNERS=(*EXPR_BROWS,EXPR_MOUTH)
MCX,MCY=327.3,240.6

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
  # A single shape owns the inner edge: no overlapping closed-mouth decal.
  # Painted at 4x density so a just-parted aperture still has a soft ink edge.
  art="""<defs>
   <linearGradient id="cavity" x1="0" y1="0" x2=".16" y2="1"><stop stop-color="#9b6269"/><stop offset=".46" stop-color="#b87379"/><stop offset="1" stop-color="#d88b89"/></linearGradient>
   <linearGradient id="tongue" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#f5b2ac"/><stop offset="1" stop-color="#d68c87"/></linearGradient>
   <clipPath id="lip"><path d="M316.3 239.8 C317.8 236.4 321.9 234.4 326.1 234.7 Q327.3 235.0 328.6 234.7 C333.1 234.6 337.1 237 338.2 239.8 C337.4 244.8 332.2 247.5 327.1 247.7 C322.1 247.3 317.5 244.4 316.3 239.8Z"/></clipPath>
  </defs>"""
  outer='M316.3 239.8 C317.8 236.4 321.9 234.4 326.1 234.7 Q327.3 235.0 328.6 234.7 C333.1 234.6 337.1 237 338.2 239.8 C337.4 244.8 332.2 247.5 327.1 247.7 C322.1 247.3 317.5 244.4 316.3 239.8Z'
  art+=path(outer,'url(#cavity)','#aa7073',.65)
  art+='<g clip-path="url(#lip)">'+path('M318.4 247.8 Q323.9 240.7 328.3 242.5 Q332.6 241.4 336.5 244.9 L334 250 H317 Z','url(#tongue)')+path('M319.3 235.6 Q326.8 237.6 335.4 235.7 Q337 233 333 232 H322 Z','#ffe5d9')+'</g>'
  art+=path('M324.2 248.8 Q327.9 249.8 330.9 248.6','none','#eeaea2',.7)
  box=(313,230,29,23)
  # Resvg with 4x supersampling directly, not a 29x23 sprite enlarged later.
  xml=f'<svg xmlns="http://www.w3.org/2000/svg" width="116" height="92" viewBox="313 230 29 23">{art}</svg>'
  tex=np.array(Image.open(BytesIO(resvg_py.svg_to_bytes(svg_string=xml))).convert('RGBA'))
  out.append(sprite(EXPR_MOUTH,tex,box,15,9))
 return out

def mouth_point(x,y,opening,bend):
 u=(x-MCX)/11.0;v=y-240.
 # Lip corner displacement increases with distance from philtrum. Stretching
 # never inverts a facet, even at full frown + full opening.
 width=.54+.40*abs(bend)+.31*opening-.11*abs(bend)*opening
 h=.145+.73*opening
 return (MCX+(x-MCX)*width, MCY+v*h - bend*3.7*(min(1.35,u*u)-.23)+opening*.72)

def painted_open_lip():
 """Manually drawn at source-pixel dimensions, then rendered to 4x texture.
 Upper corners have different tangents. No white horizontal "tooth bar":
 one small warm tooth tucks behind the upper inner rim on the viewer's right.
 """
 outer='M315.7 238.1 C317.9 237.6 319.5 236.1 322.7 236.0 C325.0 235.8 326.1 236.5 328.4 236.2 C332.1 235.8 334.8 235.3 337.7 237.2 C339.0 238.8 336.8 242.7 334.6 245.0 C332.4 247.4 329.6 248.1 326.9 247.8 C322.9 247.6 319.5 244.6 317.1 241.0 Q315.9 239.0 315.7 238.1 Z'
 defs=f"""<defs><clipPath id="ap"><path d="{outer}"/></clipPath>
 <linearGradient id="inside" x1="0" y1="0" x2=".20" y2="1"><stop stop-color="#bc777a"/><stop offset=".33" stop-color="#cf878b"/><stop offset=".76" stop-color="#e59b9b"/><stop offset="1" stop-color="#edaaa4"/></linearGradient>
 <linearGradient id="lower" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#edabaa"/><stop offset="1" stop-color="#f3b7af"/></linearGradient>
 <linearGradient id="enamel" x1="0" y1="0" x2=".20" y2="1"><stop stop-color="#edc6b7"/><stop offset=".55" stop-color="#ffecdb"/><stop offset="1" stop-color="#ffefda"/></linearGradient></defs>"""
 a=defs+path(outer,'url(#inside)')+'<g clip-path="url(#ap)">'
 # A broad tissue wash, not a detached second oval or an outlined tongue.
 a+=path('M316.2 245 C321.2 241.3 325.2 241.1 329 242.7 C331.8 242.4 335.1 243.1 337.8 244.8 L339 251 H317 Z','url(#lower)')
 a+=path('M332.0 235.8 C333.5 235.3 335.3 235.6 336.7 236.2 C336.0 238.3 335.1 239.5 334.2 240.5 C333.6 239.8 332.8 237.5 332.0 235.8 Z','url(#enamel)')
 a+=path('M315.6 237.8 C318.7 237.2 319.5 235.0 324.1 235.7 Q326.1 236.4 328.4 236.1 C332.2 235.7 335.0 234.7 338.7 237.1 L338.2 237.7 Q335.6 236.2 333.4 236.4 Q330.5 236.4 328.1 236.8 Q325.8 237.0 323.9 236.6 C320.6 236.1 318.2 238.2 315.6 238.6 Z','#b97878')+'</g>'
 # Sparse lower rim accent – not a solid contrasting outline.
 a+=path('M321.4 245.2 C323.3 246.5 324.5 247.1 327.2 247.5 Q330.0 247.9 332.1 246.9 C330.2 248.0 328.6 248.2 326.8 247.9 Q323.7 247.4 321.4 245.2 Z','#d39690')
 xml=f'<svg xmlns="http://www.w3.org/2000/svg" width="116" height="92" viewBox="313 230 29 23">{a}</svg>'
 return resvg_py.svg_to_bytes(svg_string=xml)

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
 # Texture positions, not neutral coordinates, define every deformation key.
 q=next(q for q in under if q[0]==EXPR_MOUTH);pts=[(x,y) for y in q[4] for x in q[3]]
 base=np.array([mouth_point(x,y,0,0) for x,y in pts])
 # Alternate exposed material; duplicate mesh+angular bindings from the
 # same neutral coordinates so the two surfaces never slip in a side pose.
 from copy import deepcopy
 open_node=deepcopy(node0);open_node['uuid']=1480;open_node['name']='Mouth aperture painted'
 open_node['textures']=[len(textures)];textures.append(painted_open_lip())
 root['children'].insert(root['children'].index(node0)+1,open_node)
 for p in pp:
  same=[dict(b,node=open_node['uuid']) for b in p['bindings'] if b['node']==node0['uuid']]
  p['bindings'].extend(same)
 # Blend just as the aperture parts, not when the tooth is in full view.
 # Closed expression keys use the old material exactly; zero is not a
 # squashed duplicate of the open material sitting over the old lip.
 ks=[0.,.08,.20,1.]
 vals=[[(np.array([mouth_point(x,y,o,b) for x,y in pts])-base).round(5).tolist() for b in (-1,0,1)] for o in ks]
 def binding(nd,name,values):
  return dict(node=nd['uuid'],param_name=name,values=values,isSet=[[True]*3 for o in ks],interpolate_mode='Linear')
 tint=[.62,.54,.65]
 blend=[0.,.57,1.,1.]
 ink=[[min(1.,c+o*(1-c)) for c in tint] for o in ks]
 bindings=[binding(nd,'deform',vals) for nd in (node0,open_node)]
 bindings += [binding(node0,'opacity',[[round(a*(1-t),5) for a in row] for row,t in zip(ink,blend)]),
              binding(open_node,'opacity',[[round(a*t,5) for a in row] for row,t in zip(ink,blend)])]
 pp.append(dict(uuid=142,name='Mouth shape',is_vec2=True,min=[0,-1],max=[1,1],defaults=[0,0],axis_points=[ks,[0,.5,1]],bindings=bindings))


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
