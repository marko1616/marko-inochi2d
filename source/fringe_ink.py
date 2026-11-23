def refine_fringe(hair):
 """Restore the hair-owned filament above the left brow, in source coordinates.

 The old aperture cut a single oversized triangle from the fringe, including
 the rising edge that parts above the eyebrow. This piece traces both tines:
 its ink is original hair-line artwork and moves with the fringe, never the brow.
 """
 box=(0,0,573,302);yy,xx=np.indices((302,573));xx=xx+.5;yy=yy+.5
 # Hair and skin meet at x~298,y153, not x300,y129. Trace up between both tines
 # rather than connecting their endpoints with a broad diagonal.
 d='M263 124 Q285 108 305 113 C300 125 297.3 140 298.1 151.6 Q296.6 155.4 294.1 160.9 C291.3 169.3 286.4 183.4 283.2 190.7 Q282.2 193.3 279.8 194.2 L275.6 194.1 C278.9 185.4 281.5 176.3 284.4 166.8 C281.7 177.7 276.0 192.5 270.7 201.9 Q267.8 198.6 265 192.6 C261 170 260 144 263 124 Z'
 mid='M298.1 151.5 C297.7 161.4 298.5 172.4 301.5 181.8 C304.3 191.1 308.2 200.3 314.2 207 Q309.1 194 308.6 181.9 Q311.4 193.4 320.4 203.1 L324 203 L324 127 L299.7 126 Z'
 def matte(d):return render(path(d,'white'),box)[:,:,3].astype(float)/255.
 pair=[matte(d),matte(mid)]
 # Feather the replacement into intact texture above and on the outside.
 # Keep existing internal ownership away from the faulty aperture.
 zone=(np.clip((yy-127)/13,0,1)*np.clip((xx-265)/4,0,1)*np.clip((323-xx)/7,0,1)*np.clip((206-yy)/4,0,1))
 # The original baker faintly drew its eyebrow through translucent strands;
 # remove this forehead line from the hair itself, following fibre tangent. The
 # independently posed brow underneath will show through the actual openings.
 Y=yy.astype('float32')-.5;X=xx.astype('float32')-.5
 by=np.interp(X,[264,269,274,280,284,291,297,301,306],[184,179.3,176.7,173.7,172.1,170.4,170.3,170.7,172.3])
 cut=np.clip((2.5-abs(Y-by))/1.05,0,1)*np.clip((X-264)/4,0,1)*np.clip((306-X)/4,0,1)
 tangent=np.interp(X,[265,278,285,290,295,302,308],[-.10,-.38,-.38,-.39,-.3,.16,.23])
 source=im[:302].copy()
 up=cv2.remap(source,(X-3.4*tangent).astype('float32'),Y-3.4,cv2.INTER_LINEAR)
 down=cv2.remap(source,(X+3.4*tangent).astype('float32'),Y+3.4,cv2.INTER_LINEAR)
 clean=(up.astype(float)+down.astype(float))*.5
 srcpaint=source*(1-cut[:,:,None])+clean*cut[:,:,None]
 # Subpixel tracing restored at the point of separation. Use a narrow, soft
 # tapered ribbon inside the edge, not an outline around the entire forehead.
 ink=matte('M298 151.5 Q297.6 154.1 295.6 158.1 C291.9 166.7 288.4 179.1 283.1 190.6 Q285.8 183.1 288.4 174.8 C291.4 165.1 295.4 156.0 297.5 152.9 Z')
 new=[]
 for q in hair:
  n,t,(x,y,w,h),xs,ys=q
  if n not in ['Fringe L','Fringe center','Cheek L']:new.append(q);continue
  full=np.zeros((302,573,4),'uint8');full[y:y+h,x:x+w]=t
  m=pair[0] if n=='Fringe L' else pair[1] if n=='Fringe center' else np.zeros_like(zone)
  a=full[:,:,3]/255.;na=a*(1-zone)+m*zone
  # Preserve antialias coverage at the inked taper. Hair palette is sampled only
  # inside the traced ribbon; the whitespace below/right belongs to the face.
  cleanold=full[:,:,:3]*(1-cut[:,:,None])+clean*cut[:,:,None]
  col=cleanold*(a*(1-zone))[:,:,None]+srcpaint*(m*zone)[:,:,None]
  col/=np.maximum(1.e-5,na)[:,:,None]
  if n=='Fringe L':
   factor=(ink*.70)[:,:,None];col=col*(1-factor)+np.array([160,92,91])*factor
  full[:,:,:3]=np.clip(col,0,255).round().astype('uint8');full[:,:,3]=np.round(255*na).astype('uint8')
  new.append(cropart(n,full,6))
 return new
