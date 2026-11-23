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
 # Continue bare trouser silhouette and fold values under both panels. Avoid a flat
 # row of repeated pixels or a frozen silhouette of the former cast shadow.
 yy,xx=np.indices(body.shape[:2])
 for k in (0,1):
  side=(xx<303) if not k else (xx>341)
  left=np.interp(yy,[602,644,681,706],[235,232,227,223])
  right=np.interp(yy,[602,644,681,706],[415,418,422,425])
  al=np.clip((xx-left if not k else right-xx)+.5,0,1)
  active=side&(yy>=608)&(yy<689)
  light=.90+.10*np.clip((yy-613)/65,0,1)
  # Advect the visible crease map back towards the waist, then feather into source.
  sx=np.clip(np.rint(xx+(0.08 if not k else -.08)*(yy-688)).astype(int),0,572)
  sy=np.rint(688+.23*(yy-688)).astype(int).clip(0,1023)
  sx=np.where(k==0,np.maximum(sx,232),np.minimum(sx,416))
  rgb=im[sy,sx].astype(float)*light[:,:,None];f=np.clip((689-yy)/17.,0,1);f*=active
  body[:,:,:3]=np.round(rgb*f[:,:,None]+body[:,:,:3]*(1-f[:,:,None])).clip(0,255).astype('uint8')
  body[:,:,3]=np.round(255*al*f+body[:,:,3]*(1-f)).astype('uint8')
 return parts
