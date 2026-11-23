def refine_face(under,eyesOut):
 """Retain first-party neutral artwork on a painted skull; never transfer hair/eye pixels to the skin.

 Designed to be exec'd in build.py's art context (im, sprite, path, render, np).
 All sprite boxes and mesh layout are preserved.
 """
 def repl(q,ar):
  return (q[0],ar,q[2],q[3],q[4])
 # Traced lower jaw, in source-space coordinates. Overlap under the temple is inferred;
 # from cheek (at y=237) to chin, the contour follows the source image itself.
 knots=[184,200,213,221,229,235,238,240,242,244,246,248,250,252,254,256,258,260,261.5,262.6]
 left=[255,258,263,267,274,281.5,284,285,287,288.8,290.9,293.2,296.5,300.1,304.3,308.8,314,319.7,324,327]
 right=[396,393,389,384,377,371,369.6,368.6,367.5,365.8,363.6,361.4,358.6,354.8,350.4,345.7,340.8,334.8,330.8,327]
 out=[]
 for q in under:
  nm,t,(x,y,w,h),gx,gy=q
  if nm not in ('Scalp','Face paint','Brows and closed lids'):out.append(q);continue
  if nm=='Brows and closed lids':
   # Closed lashes lie entirely within the open reconstructed white. No line or skin
   # patch peeks out from under the eye when open; they reappear as the aperture closes.
   brow=path('M276 181.8 Q286.5 174.3 301 178.4 Q304 179.1 305.3 180 Q289 176.4 278.5 182.7 Q277 183.5 276 181.8 Z','#bb8580')+path('M346 179.8 Q358.2 173.6 372.3 179.8 L375 182.5 Q362.1 177.1 351.8 179.1 Z','#bb8580')
   out.append(repl(q,render(brow,q[2])));continue
  Y,X=np.indices((h,w),dtype=float);X+=x+.5;Y+=y+.5
  L=np.interp(Y,knots,left);R=np.interp(Y,knots,right)
  # The chin line is shallow: convert row-wise horizontal offsets to signed
  # normal distances, otherwise its 1px stroke degenerates into separated dots.
  dl=np.gradient(L,axis=0);dr=np.gradient(R,axis=0)
  dist=np.minimum((X-L)/np.hypot(1.,dl),(R-X)/np.hypot(1.,dr));orig=t.astype(float)
  coverage=np.clip(dist+.55,0,1)*np.clip(263.1-Y,0,1)
  transition=np.clip((Y-184)/32.,0,1)
  alpha=orig[:,:,3]*(1-transition)+255*coverage*transition
  # Actual underside line just ~1 px, not a second displaced shape under the chin.
  line=np.clip(1.32-dist,0,1)*np.clip((Y-216)/21.,0,1)
  if nm=='Scalp':
   paint=orig[:,:,:3].copy()
   paint[(orig[:,:,3]==0)&(coverage>0)]=[250,215,200]
   col=np.array([186,121,117]);paint=paint*(1-line[:,:,None])+col*line[:,:,None]
  else:
   # Landmark material (nose highlight centred y=219, not y=233) is unobscured
   # at source resolution. Each cheek is transferred only through its own patch.
   def oval(px,py,rx,ry):
    ds=((X-px)/rx)**2+((Y-py)/ry)**2
    return np.clip((1.-ds)/.44,0,1)
   wt=np.maximum.reduce([oval(327.,222.4,11.,8.3),oval(327.6,240.4,18,8.6),
                         oval(301,225.5,8,2.0),oval(352.5,224.8,7,2.0)])
   # The uninterrupted inner cheek/chin underneath these patches.
   base=np.zeros_like(orig[:,:,:3])+[255,223,209]
   side=np.clip((np.abs(X-327.)-15)/55.,0,1)*np.clip((255-Y)/30,0,1)
   base+=side[:,:,None]*np.array([-9,-18,-15])
   for xx in (290.5,362):
    bl=.5*np.exp(-((X-xx)/15.)**2-((Y-224.5)/6.)**2)
    base=base*(1-bl[:,:,None])+np.array([252,179,168])*bl[:,:,None]
   source=im[np.floor(Y).astype(int),np.floor(X).astype(int)].astype(float)
   # Small tone separation on very low-contrast original mouth and nose; position/shape unchanged.
   accent=oval(327.2,240.6,6.5,2.8)+.7*oval(327.1,222.1,3.9,3.5)
   source+=(source-np.array([254,222,209]))*accent[:,:,None]*.70
   paint=base*(1-wt[:,:,None])+source*wt[:,:,None]
   paint=paint*(1-line[:,:,None])+np.array([183,117,113])*line[:,:,None]
   alpha*=np.clip((Y-159.)/33.,0,1)*np.clip(dist-.5,0,1)
  out.append(repl(q,np.dstack([np.clip(paint,0,255),np.clip(alpha,0,255)]).round().astype('uint8')))
 # Isolate actual lash pigment; never include the rectangular eye crop's skin in the
 # moving surround. The actual iris, sclera and its mask remain separate and unchanged.
 eo=[]
 for q in eyesOut:
  nm,tex,(x,y,w,h),gx,gy=q
  if not nm.endswith('surround'):eo.append(q);continue
  Y,X=np.indices((h,w));X+=x;Y+=y
  src=im[Y,X].astype(float);value=src[:,:,0]
  left=nm=='Eye L surround'
  lo=269 if left else 339
  # Precisely bounded original eyelid plus the tapering outer lash.
  outline=('M269.7 203.0 Q274 193.6 282.8 191.2 Q288.4 188.8 297.9 189.8 Q306 191.6 310.9 201.3 L309.7 205 Q306.3 198.8 301.4 197.5 Q292.1 192.8 284 198.3 Q279.5 201.2 280.4 209.4 Q280.9 214 284 217.7 Q277.4 215.5 275.3 208.9 Q272.2 208.1 269.7 203 Z'
   if left else 'M341 201.5 Q344.4 192.8 351.7 190.3 Q361.2 187.4 369.4 191.5 Q374 193.1 377.7 196.4 L382.9 196.7 L379.5 199 Q381.4 200.4 383.5 203.7 Q380.6 208 376.6 210 Q373 215.8 368.4 217.4 Q371.8 210.4 370.7 204.3 Q369.1 197.8 363.6 196.3 Q351.3 192.3 341 201.5 Z')
  mat=render(path(outline,'white'),q[2])[:,:,3]/255.
  warm=(src[:,:,0]>src[:,:,2]+3)
  a=mat*np.clip((243-value)/38,0,1)*warm
  eo.append(repl(q,np.dstack([src,a*255]).round().astype('uint8')))
 return out,eo

def blink_delta(x,y,n):
 # The eyelid occludes a round sclera/iris; the iris must never be squashed.
 if n.endswith(' iris'):return (0,0)
 if n.endswith(' white'):
  cx=291 if ' L ' in n else 361;u=(x-cx)/18.
  return (0,216.3-4.2*min(1.6,u*u)-y)
 if n.endswith(' surround'):
  cx=291 if ' L ' in n else 361
  u=(x-cx)/18.
  upper=190.3+9.3*min(1.45,u*u)
  thickness=np.clip((y-upper)/6.,0.,1.6)
  closed=215.8-4.2*min(1.6,u*u)
  return (0,closed+1.7*float(thickness)-y)
 return (0,0)
