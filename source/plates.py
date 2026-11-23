# Traced in source coordinates. First and last columns bound the lock envelope;
# separate inner silhouette describes the collar/sleeve hidden by the strand.
rows=np.array([
[257,234,254,250],[268,232,253,249],[282,229,250,247],[296,217,245,244],[309,203,238,240],[320,185,232,238],[330,177,218,230],[340,172,208,224],[350,163,199,219],[360,153,194,213],[370,145,192,207],[380,142,194,201],[390,141,199,195],[400,143,204,189],[410,149,209,181],[420,164,216,173],[430,184,217,168],[440,193,216,155],[450,191,215,145],[460,186,211,136],[469,174,205,127],[479,166,199,121],[489,162,193,120],[500,166,184,123],[510,168,187,125],[520,174,194,121],[530,180,201,118],[540,190,204,124],[552,195,204,128],[557,196,204,131]])
def setup_plates():
 # Repaint interrupted collar and sleeve, preserving original cloth outside traced ribbon.
 for side in [0,1]:
  def xx(x):return int(x) if not side else 649-int(x)
  for y in range(257,558):
   lo,hi,edge=[np.interp(y,rows[:,0],rows[:,k]) for k in [1,2,3]]
   if side:lo-=7;hi+=7
   lo=int(lo)-2;hi=int(hi)+2
   for x in range(lo,hi+1):
    q=xx(x);rgb=im[y,q].astype(float);r,g,b=rgb
    # Above the shoulder all visible pixels outboard of the coat are hair.
    if x<edge and y<426:body[y,q]=0;continue
    if y<320:
     if x>edge+4:continue
     sample=im[y,xx(int(max(hi,edge))+4)].copy()
    elif y<446:
     if x>=edge and (r-g<34 and x>edge+2 and r>225 and y>394):continue
     sample=im[y,xx(int(max(hi,edge))+3)].copy()
     seam=np.interp(y,[320,370,400,420,440,450],[253,227,220,217,204,192])
     if x<seam:
      sample=np.array([246,220,209]) + int(5*math.sin((y-400)/17))
      if x<edge+1.5:sample=[167,145,145]
     elif np.max(sample)>185:sample=[84,79,94]
    else:
     if r<125 or (r-g<32 and r>233 and y<488):continue
     if y>530 and a[y,q]<.65:body[y,q]=0;continue
     # dark insert beneath the lower hair and narrow strip of ivory above diagonal sleeve seam
     seam=np.interp(y,[446,460,476,492],[198,186,174,159])
     sample=[246,220,210] if y<492 and x<seam else im[y,xx(hi+3)].copy()
     if y>=534 and x>=np.interp(y,[534,547,558],[201,180,172]):body[y,q]=0;continue
    body[y,q]=[*sample,255]
 # Re-ink the two navy panels and their uninterrupted diagonal piping.
 for side in [0,1]:
  for y in range(395,552):
   edge=np.interp(y,[395,410,426,440,454,470,486,501,520,534,547,552],[220,218,213,204,191,180,165,158,163,172,179,181])
   lo,hi=[np.interp(y,rows[:,0],rows[:,k]) for k in [1,2]]
   if side:lo-=7;hi+=7
   for x in range(int(lo)-3,int(hi)+4):
    q=649-x if side else x
    if body[y,q,3]<150 or x<edge-4:continue
    h=np.clip((x-edge+1)/2,0,1)
    fabric=np.array([246,220,209])+2*math.sin(y/9)
    panel=np.array([69,65,81])+8*math.cos((x-edge)/11+y*.04)
    body[y,q,:3]=fabric*(1-h)+panel*h
 # Remove detached remnants outside the corrected silhouette.
 _,cc,st,_=cv2.connectedComponentsWithStats((body[:,:,3]>15).astype('uint8'));body[cc!=1+st[1:,4].argmax(),3]=0
 # Use smooth Hermite centre lines, designed widths and painted contour, shadow, dye and highlight.
def strand(side,kind):
 keys=np.array([[252,246,8],[280,240,10],[309,222,10],[340,192,10],[369,162,9],[391,161,9],[414,189,8],[438,204,7],[458,199,6],[482,178,4.4],[504,177,3.3],[528,191,1.6],[548,199,.12]])
 yy=np.linspace(252,548,594); seg=np.minimum(len(keys)-2,np.searchsorted(keys[1:,0],yy));dy=np.diff(keys[:,0])[seg]; t=(yy-keys[seg,0])/dy
 def herm(col):
  v=keys[:,col];m=np.gradient(v,keys[:,0]);return (2*t**3-3*t*t+1)*v[seg]+(t**3-2*t*t+t)*dy*m[seg]+(-2*t**3+3*t*t)*v[seg+1]+(t**3-t*t)*dy*m[seg+1]
 x=herm(1); w=herm(2);phase=(yy-252)/296
 if side:x=649-x+7*np.sin(phase*8.3)*np.sin(phase*np.pi)
 off=(1 if not side else -1)
 w*=np.minimum(1,(yy-251)/12)
 if kind=='Under':x+=off*(22*np.sin(phase*np.pi*3.2)*np.sin(np.pi*phase));w*=.78
 if kind=='Wisp':x-=off*(21*np.sin(phase*np.pi*2.5)*np.sin(np.pi*phase));w*=.17
 x0=int(x.min()-18);x1=int(x.max()+18);y0=249;y1=551;S=4
 img=np.zeros(((y1-y0)*S,(x1-x0)*S,4),'uint8')
 def ribbon(l,r,color):
  ls=x+off*w*l;rs=x+off*w*r;p=np.vstack([np.c_[ls,yy],np.c_[rs[::-1],yy[::-1]]]);cv2.fillPoly(img,[np.round((p-[x0,y0])*S).astype('int32')],(*color,255),lineType=cv2.LINE_AA)
 if kind=='Under':
  for l,r,c in [(-1,1,(162,116,122)),(-.87,.9,(222,165,157)),(-.55,.39,(170,162,192)),(-.38,.14,(200,196,218))]:ribbon(l,r,c)
 elif kind=='Main':
  for l,r,c in [(-1,1,(174,116,118)),(-.92,.9,(236,172,161)),(-.84,.32+.19*np.sin(phase*10),(254,215,201)),(-.72,-.46+.18*np.sin(phase*8),(255,230,215))]:ribbon(l,r,c)
 else:ribbon(-1,1,(228,166,159))
 size=(x1-x0,y1-y0);p=np.array(Image.fromarray(img).resize(size,Image.Resampling.LANCZOS))
 return (('L' if not side else 'R')+' lock '+kind,p,(x0,y0,*size),np.linspace(x0,x1,6).tolist(),np.linspace(y0,y1,30).tolist())
