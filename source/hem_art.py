def hem_plates(parts):
 # Separate navy knitted waistband from the contact shadow it casts on the trousers.
 # v5 carried brown trouser patches in the moving hem and left a second dark edge behind.
 for k in (0,1):
  n,img,(x0,y0,w,h),gx,gy=parts[k]
  kx,ky=([193,204,208,210,215,224,233,243,255,279,300,303],[633,646,651.0,651.6,650.9,648.2,646.7,645.5,643.9,641.3,637.6,637.5]) if k==0 else ([340,355,375,395,409,420,429,433,435,444],[637.7,640.2,643,645.2,646.9,649,651.4,652.5,651.5,644])
  Y,X=np.indices((h,w));Y+=y0;X+=x0
  floor=np.interp(X,kx,ky);clipmask=np.clip(floor+.65-Y,0,1)
  img[:,:,3]=np.rint(img[:,:,3]*clipmask)
  bad=(Y>626)&(img[:,:,3]>0)&(img[:,:,0].astype(float)-img[:,:,2]>6)
  prev=np.clip(np.minimum(Y-4,floor.astype(int)-6)-y0,0,h-1)
  img[:,:,:3][bad]=img[prev,X-x0,:3][bad]
 # Extend the actual pant side seams upward from below the hem. Only the
 # obscured material is inferred. Do not stretch the paper outside the sample
 # into opaque cloth (07), nor punch a hole through the whole composite.
 # Coordinates below denote the 50%-coverage *silhouette*, in source pixels.
 for k in (0,1):
  left=k==0;sgn=1 if left else -1
  win=np.arange(205,251) if left else np.arange(394,437)[::-1]
  def traced(y):
   # Find paper -> dark contour transition on a row of exposed pant, skip
   # pale resampling overshoot. RGB projection estimates subpixel coverage.
   pixels=im[y,win].astype(float);paper=np.median(im[y,150:195],axis=0)
   dark=np.linalg.norm(np.maximum(paper-pixels,0),axis=1)
   first=np.flatnonzero(dark>65)[0]
   cand=first+np.argmax(dark[first:first+3])
   target=.5*dark[cand];j=next(i for i in range(max(0,first-1),cand+1) if dark[i]>=target)
   frac=np.clip((target-dark[j-1])/max(dark[j]-dark[j-1],1),0,1)
   return win[j-1]+sgn*frac
  obs_y=np.arange(661,723)
  edges=np.array([traced(y) for y in obs_y]);edges=np.convolve(np.pad(edges,2,mode='edge'),[.08,.20,.44,.20,.08],mode='valid')
  def E(y):return np.interp(y,obs_y,edges)
  for y in range(608,708):
   # Anchor at both the hidden upper panel and the traced exposed edge.
   # Left/right differ in width, angle and light; not mirrored art.
   edge=np.interp(y,[607,632,650,661],[231 if left else 414,233.3 if left else 410.5,232.25 if left else 411.5,E(661)]) if y<661 else E(y)
   xs=np.arange(0,303) if left else np.arange(342,573);inside=(xs-edge)*sgn
   alpha=np.clip(inside+.5,0,1)
   sy=int(round(695+.22*(y-665)))
   srcX=E(sy)+sgn*np.maximum(1.95,inside)
   donor=np.stack([np.interp(srcX,np.arange(573),im[sy,:,c]) for c in range(3)],axis=1)
   # Re-ink the silhouette using cloth-side samples rather than carrying
   # matte/background RGB into coverage pixels. Taper the ink under light.
   u=np.clip(inside,0,20);rim=np.exp(-(u/1.2)**2)
   tint=donor*[.57,.54,.57];donor=donor*(1-rim[:,None])+tint*rim[:,None]
   donor*=.91+.09*np.clip((y-611)/68,0,1)
   old=body[y,xs].astype(float)
   # After the actual underlap, transition back to original shaded folds.
   # Remain entirely responsible for the exterior matte until well below
   # the previously fabricated edge. Do not interpolate paper into the rim.
   f=np.clip((690-y)/16,0,1)
   protect=np.clip((3.8-inside)/1.6,0,1)
   f0=np.maximum(f,protect*np.clip((708-y)/13,0,1))
   rgb=donor*f0[:,None]+old[:,:3]*(1-f0[:,None])
   a0=255*alpha
   blend=np.clip((708-y)/12,0,1)
   body[y,xs,:3]=np.rint(np.clip(rgb,0,255)).astype('uint8')
   body[y,xs,3]=np.rint(a0*blend+old[:,3]*(1-blend)).astype('uint8')
 return parts

def hem_returns():
 # The band turns *behind* the pant, not onto it. Paint a continuous folded
 # inner face well under the hidden leg, sampled in the original light, with
 # the outside edge curling up to meet the front at each side seam. A separate
 # layer behind body enforces this occlusion over the whole breathing/coat range.
 # x / lower silhouette in original source pixels. Upper lip deliberately laps
 # under the knitted front, so no matrix interpolation can expose a sliver.
 out=[]
 for side in ('L','R'):
  left=side=='L'
  xs=([208.25,208.6,209.3,210.8,214,219,224,230,238,249,260,269] if left else [378,389,399,407,414,421,427,431,433,434.25])
  lower=([645,649.8,652,653.25,654.6,656.0,657.25,658.2,659.2,659.5,659.4,658.3] if left else [658.4,659.55,660.1,659.9,658.95,657.75,656.25,654.8,653.55,651.5])
  upper=([644,642.3,641.5,641.25,640,638.8,638.3,637.2,635.4,634,633.1,633] if left else [632.8,633.1,634.7,636.25,637.3,638,639,640,640.3,643.4])
  box=(205,630,67,33) if left else (376,630,61,33)
  ox,oy,w,h=box;Y,X=np.indices((h,w),dtype=float);X+=ox;Y+=oy
  F=np.interp(X,xs,lower);U=np.interp(X,xs,upper)
  # Coverage comes only from painted contours, never RGB thresholding on
  # source pixels containing paper, the leg edge, or the old contact shadow.
  A=np.minimum.reduce([np.clip(X-xs[0]+.5,0,1),np.clip(xs[-1]-X+.5,0,1),np.clip(F-Y+.5,0,1),np.clip(Y-U+.5,0,1)])
  # Preserve the approved lining's muted navy hues. Borrow only clean inside
  # swatches; reconstruct its oblique fold and softer lower bounced light.
  t=np.clip((Y-U)/np.maximum(1,F-U),0,1)
  sidefrac=np.clip((X-xs[0])/(xs[-1]-xs[0]),0,1) if left else np.clip((xs[-1]-X)/(xs[-1]-xs[0]),0,1)
  dark=im[649 if left else 650,227 if left else 418].astype(float)
  light=im[655 if left else 656,230 if left else 417].astype(float)
  hi=np.clip(t*.82+.19*np.exp(-((sidefrac-.11)/.12)**2)+.035*np.sin(X*.53),0,1)[:,:,None]
  C=dark*(1-hi)+light*hi
  C*=1-.17*np.exp(-((F-Y)/.9)**2)[:,:,None]
  tex=np.dstack((np.rint(C),np.rint(255*A))).astype('uint8')
  out.append(sprite(side+' hem return',tex,box,9,6))
 return out
