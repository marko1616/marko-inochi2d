# Anatomical poses use a shared wrist axis and an arclength-parametrised sleeve.
# Canonical (u,s): u across sleeve, s from shoulder outward. Only the drawings
# change palm perspective. Nothing turns a back-of-hand cutout over by shear.
from functools import lru_cache
_gbeta=.515
_gc=math.cos(_gbeta);_gs=math.sin(_gbeta)
gesture_names={'L Elbow pleat','R Elbow pleat','L Fore sleeve','R Fore sleeve','L Sleeve','R Sleeve','L Cuff','R Cuff','L Glove','R Glove','L Edge glove','L Palm glove'}
_gvariants=('L Glove','L Edge glove','L Palm glove')
def gesture_opacity(n,arm):
 if n not in _gvariants:return 1.
 return float(n==_gvariants[0 if arm<.375 else 1 if arm<.625 else 2])
def _g_integrate(theta,k,length):
 if abs(k)<1e-9:return (-math.sin(theta)*length,math.cos(theta)*length)
 return ((math.cos(theta+k*length)-math.cos(theta))/k,(math.sin(theta+k*length)-math.sin(theta))/k)
# FK construction in the approved painting's material coordinates. Distances
# here are source pixels. Elbow is offset to the actual centre of the wide sleeve,
# not to the centre of a blank rectangular texture.
_GSH=28.; _GEL=122.; _GUEL=10.0
@lru_cache(maxsize=256)
def _gbones(lev,right):
 if lev>8: # supplemental path: interpolate the two bones, not images of hands
  k=(lev-9)/2
  upper=1.67+(_gbeta+.615-1.67)*k
  fore=1.48+(_gbeta+.615+1.76-1.48)*k
 elif lev<0:
  # Both sides share a true relaxed horizontal extension, not a mirrored wave.
  # Actual shoulder--elbow and elbow--wrist offsets include +-u at the joint.
  upper=_gbeta+(-lev)*(1.67-_gbeta)
  fore=_gbeta+(-lev)*(1.48-_gbeta)
 else:
  upper=_gbeta+lev*.615
  fore=upper+lev*1.76
 su,cu=math.sin(upper),math.cos(upper);sf,cf=math.sin(fore),math.cos(fore)
 sx,sy=248.-_GSH*_gs,336.+_GSH*_gc
 ex=sx-(_GEL-_GSH)*su+_GUEL*cu
 ey=sy+(_GEL-_GSH)*cu+_GUEL*su
 return sx,sy,ex,ey,su,cu,sf,cf,upper,fore
def _gpoint(u,s,lev,right,lower):
 sx,sy,ex,ey,su,cu,sf,cf,upper,fore=_gbones(lev,right)
 if lower:return (ex+(u-_GUEL)*cf-(s-_GEL)*sf,ey+(u-_GUEL)*sf+(s-_GEL)*cf,fore)
 return (sx+u*cu-(s-_GSH)*su,sy+u*su+(s-_GSH)*cu,upper)
def _fabric_point(u,s,lev,right):
 # One continuous strip of fabric around a true two-link chain. On each
 # longitudinal fibre the two offset bone axes intersect at the ellipse
 # miter. A quadratic fillet there rounds the outside and compresses the
 # inside without ever swapping the ivory and navy sides of the sleeve.
 _,_,ex,ey,sa,ca,sb,cb,ta,tb=_gbones(lev,right)
 # The wide underarm gusset compresses into the inside of the bend.
 # Without this, the bunched flat neutral forearm projects past the cuff
 # as a spike when folded. Keep this correction away from the cuff seat.
 compression=(lev-9)/2 if lev>8 else lev
 if u < -17. and compression>0.:
  k=min(1.,max(0.,(s-76.)/58.));k=k*k*(3.-2.*k)
  u=-17.+(u+17.)*(1.-.76*k*compression*compression)
 offset=u-_GUEL; along=s-_GEL
 m=math.tan((tb-ta)*.5)*offset
 # Bound the hidden miter excursion *before* rounding the corner, including
 # transparent mesh margins. Positive derivative along every material lane.
 L=max(12.+.48*m,15.-2.*m)
 if along<=-L:return _gpoint(u,s,lev,right,False)
 if along>=L:return _gpoint(u,s,lev,right,True)
 v=(along+L)/(2.*L);w=1.-v
 mx=ex+offset*ca-m*sa;my=ey+offset*sa+m*ca
 # Equivalent to a quadratic Bezier with its control at (mx,my).
 left=w*w*(L+m);rightDist=v*v*(L+m)
 return mx+left*sa-rightDist*sb,my-left*ca+rightDist*cb,ta+(tb-ta)*v
def _gframe(s,lev,right):
 return _gpoint(0.,s,lev,right,s>=_GEL)
def gesture_delta(n,x,y,arm,wrist):
 if n not in gesture_names:return [0.,0.]
 right=n.startswith('R ')
 xx=649.-x if right else x
 s=-(xx-248)*_gs+(y-336)*_gc;u=(xx-248)*_gc+(y-336)*_gs
 if n in _gvariants or n=='R Glove':
  if not right:
   # Project the hand edge-on around its long axis before each drawing
   # replacement. Only the free palm/fingers narrow; the wrist stays seated.
   q=min(1.,max(0.,arm))
   if n=='L Glove':
    f=min(1.,q/.375);f=f*f*(3-2*f);wide=1.-.52*f
   elif n=='L Edge glove':
    f=min(1.,max(0.,(q-.375)/.25));wide=.72+.16*f
   else:
    f=min(1.,max(0.,(q-.625)/.265));f=f*f*(3-2*f);wide=.53+.47*f
   h=min(1.,max(0.,(s-236.)/21));h=h*h*(3-2*h);u*=1.+(wide-1.)*h
  xp,yp,t=_gframe(234.,arm,right)
  # The articulation point lies inside the knit cuff; lateral deviation at
  # the wrist is bounded to 6 degrees relaxed or 10.5 on an open palm.
  da=wrist*(.103+.08*max(0.,arm)*(not right))
  if not right and arm>=.625:da-=.065*arm
  t+=da;outx=xp-(s-234.)*math.sin(t)+u*math.cos(t);outy=yp+(s-234.)*math.cos(t)+u*math.sin(t)
 elif n.endswith(('Sleeve','Elbow pleat')):
  outx,outy,t=_fabric_point(u,s,arm,right)
 else:
  outx,outy,t=_gpoint(u,s,arm,right,n.endswith('Cuff'))
 if right:outx=649-outx
 return [round(outx-x,4),round(outy-y,4)]
_gdefs="""<defs>
<linearGradient id="gn" x1="12%" y1="8%" x2="87%" y2="100%"><stop stop-color="#706a7b"/><stop offset=".3" stop-color="#514e60"/><stop offset=".68" stop-color="#423f50"/><stop offset="1" stop-color="#302e3b"/></linearGradient>
<linearGradient id="gi" x1="0%" y1="5%" x2="88%" y2="100%"><stop stop-color="#fff2df"/><stop offset=".48" stop-color="#fae1d3"/><stop offset=".82" stop-color="#ead1c5"/><stop offset="1" stop-color="#d2b7b0"/></linearGradient>
<linearGradient id="gr" x1="0" y1=".3" x2=".95" y2=".8"><stop stop-color="#48404f"/><stop offset=".29" stop-color="#655968"/><stop offset=".64" stop-color="#5b515f"/><stop offset="1" stop-color="#403947"/></linearGradient>
<linearGradient id="gg" x1="0" y1=".1" x2=".86" y2=".85"><stop stop-color="#37323e"/><stop offset=".35" stop-color="#4a4350"/><stop offset=".67" stop-color="#3d3743"/><stop offset="1" stop-color="#2d2935"/></linearGradient>
<linearGradient id="gp" x2=".85" y2=".92"><stop stop-color="#4e4652"/><stop offset=".5" stop-color="#49414c"/><stop offset="1" stop-color="#3a343e"/></linearGradient>
</defs>"""
def _gsprite(name,art,right=False,step=7):
 # Create payload in real source pixels with SSA alpha edges, then trace its
 # bounding box: no glove pixels, zipper fragments or grey halos from the sheet.
 m=f'matrix({_gc} {_gs} {-_gs} {_gc} 248 336)'
 if right:m='translate(649 0) scale(-1 1) '+m
 box=(76 if not right else 355,307,221,326)
 rgba=render(_gdefs+f'<g transform="{m}">'+art+'</g>',box)
 yy,xx=np.where(rgba[:,:,3]>0);l=max(int(min(xx))-2,0);r=min(int(max(xx))+3,box[2]);t=max(int(min(yy))-2,0);b=min(int(max(yy))+3,box[3])
 b2=(l+box[0],t+box[1],r-l,b-t)
 return sprite(name,rgba[t:b,l:r].copy(),b2,1+math.ceil((r-l)/step),1+math.ceil((b-t)/step))
def _gcuff(right):
 d='M-22 210 Q-4 206 18 212 Q20 213 20 217 L15 237 Q13 241 2 241 Q-10 241 -16 237 L-22 216 Q-23 213 -22 210 Z'
 ink=path(d,'url(#gr)','#453d47',1)
 for u in np.arange(-19,19,3.35):
  top=210.5+abs(u)*.10;bot=238.8-abs(u)*.12
  ink+=path(f'M{u:.1f} {top+1:.1f} Q{u*.96:.1f} 223 {u*.76:.1f} {bot:.1f}','none','#776a75',.58)
 ink+=path('M-17 236 Q-2 241 15 237','none','#403946',.85)
 return _gsprite(('R ' if right else 'L ')+'Cuff',ink,right,5)
def _gglove(kind,right):
 # u negative is thumb side when the raised subject-right palm faces viewer.
 # Corded leather marks follow the back, disappear on edge, then reveal
 # thenar/hypothenar pads instead of flipping the old hand artwork.
 if kind=='relax':
  d='M-12 228 Q-2 224 10 227 Q13 232 13 241 L14 252 Q15 259 12 266 L8 284 Q7 289 4.5 289 Q2.1 289 2.6 284 L4 271 L.9 291 Q.2 295 -2.4 294 Q-5 293 -4.3 289 L-3.2 273 L-6.8 295 Q-7.6 299 -10.4 298 Q-13.2 297 -12.5 292 L-10.7 275 L-15 289 Q-16.5 293 -19 292 Q-21.5 291 -20 286 L-15.2 265 Q-16 262 -16 260 Q-18 264 -21 267 Q-25 271 -27 268 Q-29 266 -27 263 L-19 249 Q-15 242 -14 233 Z'
  ink=path(d,'url(#gg)','#39333e',.95)
  ink+=path('M-10 240 C-6 236 5 236 8 240 Q12 246 9 253 Q5 252 2 254 Q-5 254 -10 259 C-10 252 -7 247 -10 240 Z','#4e4752')
  ink+=path('M-15 253 Q-19 260 -24 265 M-9 272 Q-13 279 -15 287 M-2 267 L-4 280 M6 267 L4.5 278','none','#5c5260',.77)
  ink+=path('M-13 262 Q-7 258 -3 259 M1 257 Q5 255 9 256','none','#332e39',.85)
 elif kind=='edge':
  d='M-12 227 Q-1 224 11 228 L12 241 Q14 252 11 262 L7 282 Q6 286 3.5 286 Q.7 285 1.5 281 L4 265 L.5 289 Q0 294 -2.4 293 Q-4.9 292 -4.3 287 L-3 270 L-7 294 Q-7.8 298 -10 297 Q-12 296 -11.6 292 L-9 272 L-15 291 Q-16 295 -18.4 294 Q-20.5 293 -19 288 L-13 264 Q-12 261 -13 260 Q-16 263 -19 269 Q-21 273 -24 272 Q-27 271 -25 266 L-19 251 Q-16 245 -14 241 Z'
  ink=path(d,'url(#gg)','#38333e',1)
  ink+=path('M-10 244 Q-7 238 0 239 Q5 245 6 253 Q3 259 -6 264 Q-4 256 -10 252 Z','#504854')
  ink+=path('M-12 258 Q-9 253 -9 249 M-8 266 Q-2 262 5 261 M-16 274 L-17 280','none','#655963',.8)
 else:
  d='M-13 226 Q-1 224 10 227 C10 233 12 237 15 241 Q18 246 18 253 L22.5 270 Q23.3 274 20.8 275 Q18.1 275.8 16.5 272.1 L11.4 260.2 Q12.6 269.1 14 279.5 Q14.3 284.2 11.4 285 Q8.4 285.4 7.6 280.9 L3.8 263.2 Q3.8 274.2 3.6 287.3 Q3.4 292 0.4 292.2 Q-2.7 292.3 -3.1 287.7 L-4.8 264 Q-7.6 275 -10.1 283.7 Q-11.5 288.6 -14.4 287.4 Q-16.6 286.4 -15.7 281.8 L-11.6 259.2 Q-11.1 254.8 -14.7 254.5 Q-17.8 255 -22.5 261.5 Q-25.7 265.5 -28.5 263.8 Q-31.3 261.7 -28.3 257.4 L-18.5 244.1 Q-15 240 -14 236 Z'
  ink=path(d,'url(#gp)','#3c353f',1)
  ink+=path('M-11 237 Q-7 233 -4 236 Q3 241 1 249 Q-3 254 -9 256 Q-5 251 -8 246 Q-11 242 -11 237 Z','#625662')
  ink+=path('M7 239 Q13 241 13 250 Q10 254 7 254 Q9 246 5 241 Z','#504650')
  ink+=path('M-12 251 Q-9 245 -4 245 M-4 256 Q4 253 11 254 M-7 260 L-3 258 M-11.8 273.8 L-8.2 275 M-1.8 278 L2 278 M9 274 L12 273.5 M17.5 266.6 L20 266','none','#655966',.78)
  ink+=path('M-13 247 Q-19 251 -23 259','none','#766571',.75)
 # Relaxed anatomical right hand: thumb turns inward toward the thigh,
 # while the frontal raised palm has thumb on the opposite side of the
 # forearm's local plane. At the rotation seam only the short edge view is used.
 if kind=='relax':ink='<g transform="scale(-1 1)">'+ink+'</g>'
 if kind=='edge':
  bridge=path('M-13 227 Q0 223 13 228 L13 236 Q12 242 8 248 L-8 248 Q-12 244 -14 236 Z','url(#gg)','#39333e',.75)
  ink=bridge+'<g transform="scale(.67 1)">'+ink+'</g>'
 return _gsprite(('R ' if right else 'L ')+{'relax':'Glove','edge':'Edge glove','palm':'Palm glove'}[kind],ink,right,4)
# v7 layering: actual jacket yoke over the sleeve (art in neutral coordinates).
exec(Path('sleeve_art.py').read_text())
exec(Path('hand_art.py').read_text())
def gesture_parts():
 ls,ly=_weave_side(False);rs,ry=_weave_side(True)
 return [*_left_hand_parts(),*_right_hand_parts(),ls,_elbow_pleat(ls),_gcuff(False),rs,_elbow_pleat(rs,True),_gcuff(True),ly,ry]
