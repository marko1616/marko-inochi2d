def hem_plates(parts):
 # Separate navy knitted waistband from the contact shadow it casts on the trousers.
 # v5 carried brown trouser patches in the moving hem and left a second dark edge behind.
 for k in (0,1):
  n,img,(x0,y0,w,h),gx,gy=parts[k]
  kx,ky=([193,205,215,226,231,236,253,279,300,303],[633,648,655,658,648,646,644,641,637,637]) if k==0 else ([340,355,375,395,410,415,420,430,444],[637,639,642,645,647,657,658,655,644])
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
