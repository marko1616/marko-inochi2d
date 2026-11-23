import resvg_py
def render(art,box):
 x,y,w,h=box
 xml=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}">{art}</svg>'
 return np.array(Image.open(BytesIO(resvg_py.svg_to_bytes(svg_string=xml,zoom=2))).convert('RGBA').resize((w,h),Image.Resampling.LANCZOS))
def path(d,f,stroke='',width=1):
 return f'<path d="{d}" fill="{f}"'+(f' stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"' if stroke else '')+'/>'
def sprite(n,art,box,nx=8,ny=12):
 x,y,w,h=box; ar=render(art,box) if isinstance(art,str) else art
 return n,ar,box,np.linspace(x,x+w,nx).tolist(),np.linspace(y,y+h,ny).tolist()
def mask(d):
 return render(path(d,'white'),(0,0,573,302))[:,:,3]
def cropart(name,arr,step=13):
 yy,xx=np.where(arr[:,:,3]>0)
 x=max(0,xx.min()-1); y=max(0,yy.min()-1);r=min(arr.shape[1],xx.max()+2);b=min(arr.shape[0],yy.max()+2);box=tuple(map(int,(x,y,r-x,b-y)))
 return sprite(name,arr[y:b,x:r].copy(),box,max(3,math.ceil((r-x)/step)+1),max(3,math.ceil((b-y)/step)+1))
def front_hair():
 # Regions follow visible growth & overlap, not vertical strips. Trace lower silhouette and
 # complete only a narrow hidden overlap; moving layers stay pinned at the crown.
 ds=[
 ('Cheek L','M260 139 C248 169 244 188 247 211 C246 239 263 252 291 278 C273 274 269 271 262 264 Q266 276 273 279 C248 268 237 254 235 235 Q229 250 236 258 C221 251 225 230 228 216 C226 190 244 159 260 139 Z'),
 ('Cheek R','M394 137 C406 151 422 183 425 212 C430 237 422 249 420 258 Q420 246 417 241 C412 259 398 273 380 280 Q386 273 387 267 Q378 275 360 280 C379 261 392 246 398 229 C405 200 397 158 394 137 Z'),
 ('Fringe L','M319 99 C298 100 281 123 274 146 C268 163 264 188 270 210 Q265 204 262 196 Q260 202 262 211 C247 189 251 160 263 136 C276 113 296 100 319 99 Z'),
 ('Fringe R','M330 99 C355 101 378 117 388 141 C399 168 399 190 384 205 Q382 194 374 191 Q361 179 350 151 C344 126 338 111 330 99 Z'),
 ('Fringe center','M323 99 C338 101 348 123 351 144 C355 173 346 193 340 206 Q337 200 337 195 Q332 204 340 211 C321 205 313 194 307 181 Q308 195 316 207 C296 192 291 169 292 147 C292 122 306 104 323 99 Z')]
 srcface=body[:302].copy(); total=np.zeros((302,573),'uint8');pending=[]
 # Assign each source pixel once (nearer lock wins).
 for n,d in reversed(ds):
  m=mask(d);m=np.minimum(m,255-total);total+=m
  tex=srcface.copy();tex[:,:,3]=np.minimum(tex[:,:,3],m)
  if n.startswith('Cheek'):
   # A face lock is hair only. Trace the notch between the two tufts: the old
   # rectangle contained both a white background triangle and a navy collar sliver.
   Y,X=np.indices(tex.shape[:2]);U=X if n.endswith('L') else 650-X
   edge=np.interp(U,[211,226,233,240,246,251,254,256,263,270,279,286,293,300],[246,250,255,253,257,259,254,251,258,264,271,277,282,276])
   trim=(Y>edge-1)&(Y>246)
   tex[:,:,3]=np.minimum(tex[:,:,3],np.where(trim,np.clip(edge-Y+.35,0,1)*255,255)).astype('uint8')
   rgb=tex[:,:,:3].astype(int)
   tex[:,:,3][(Y>249)&((rgb[:,:,0]-rgb[:,:,2]<10)|(rgb[:,:,0]<103))]=0
  pending.append(cropart(n,tex,8))
 # Extend the colour beyond cut edges using local reconstruction. Large interiors
 # remain covered; forehead and temple material replace hair around free ends.
 ed=(total>35).astype('uint8');paint=cv2.inpaint(srcface[:,:,:3].copy(),ed,4,cv2.INPAINT_TELEA)
 Y,X=np.indices(ed.shape)
 skin=(Y>171)&(Y<217)&(X>277)&(X<374)&(ed>0)
 z=np.clip((Y-172)/22.,0,1)[:,:,None]
 cc=np.array([236,184,170])+(np.array([255,223,208])-np.array([236,184,170]))*z
 paint[skin]=cc[skin]
 body[:302,:,:3]=np.where(ed[:,:,None]>0,paint,srcface[:,:,:3])
 # Match outer silhouette under the tips instead of leaving a second opaque tip.
 rim=cv2.dilate((srcface[:,:,3]<25).astype('uint8'),np.ones((7,7),'uint8'))
 body[:302,:,3][(rim!=0)&(ed!=0)]=0
 return list(reversed(pending))
DEFS="""<defs><linearGradient id="iv" x2=".9" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#fff1df"/><stop offset=".55" stop-color="#f7dfd2"/><stop offset="1" stop-color="#ceb4b1"/></linearGradient><linearGradient id="nav" x1="0" y1="0" x2=".85" y2="1"><stop stop-color="#686477"/><stop offset=".55" stop-color="#494655"/><stop offset="1" stop-color="#353140"/></linearGradient><linearGradient id="cuf" x2=".85" y2="1"><stop stop-color="#696171"/><stop offset="1" stop-color="#3b3543"/></linearGradient></defs>"""
def armset(side):
 # Left on screen; opposite sleeve has the same construction, different glove from source.
 tr='translate(649,0) scale(-1,1)' if side else 'translate(0,0)';prefix=['L ','R '][side]
 def group(parts):return DEFS+f'<g transform="{tr}">'+''.join(parts)+'</g>'
 outer='M243 317 C258 314 270 328 269 347 Q266 381 252 413 C242 444 224 474 214 505 Q213 521 202 528 Q191 532 178 540 Q166 543 149 532 Q136 526 130 523 Q119 527 115 515 Q111 508 121 501 Q119 494 119 485 C119 469 136 457 152 442 Q173 424 186 401 L210 354 C220 336 227 321 243 317 Z'
 iv='M243 318 C253 316 263 321 267 335 Q252 346 242 369 L219 399 Q212 414 201 421 C190 440 172 457 159 479 Q150 494 151 505 Q148 515 146 531 Q136 525 130 523 Q119 527 115 515 Q111 508 121 501 Q119 494 119 485 C119 469 136 457 152 442 Q173 424 186 401 L210 354 C220 336 228 321 243 318 Z'
 art=group([path(outer,'url(#nav)','#524a55',1.1),path(iv,'url(#iv)','#ac9697',.8),
 path('M216 351 Q225 332 240 324 Q228 341 219 364 Z','#ffeddf'),
 path('M184 409 Q175 430 151 448 Q173 438 195 415 Q188 418 184 409 Z','#dec3bb'),
 path('M122 482 Q130 473 143 471 Q133 479 130 489 Q127 494 122 482 Z','#fce7d8'),
 path('M121 502 Q131 496 144 496 Q134 499 129 506 Q122 511 116 513 Z','#ddbeb5'),
 path('M151 503 Q154 490 163 478 C152 502 159 518 172 530 Q160 526 150 520 Z','#363344'),
 path('M213 450 Q221 445 234 426 Q229 443 215 459 L204 482 Q206 464 213 450 Z','#575466'),
 path('M174 536 Q189 528 198 516 Q195 528 180 537 Z','#302e3c'),
 path('M213 354 Q218 356 223 362','none','#b39998',.8)])
 box=(105 if not side else 371,310,172,239)
 sleeve=sprite(prefix+'Sleeve',art,box,15,25)
 cuffpath='M122 519 Q135 517 149 526 L162 535 Q158 547 149 557 Q140 558 116 545 Q111 542 115 535 Z'
 cuffs=[path(cuffpath,'url(#cuf)','#413a46',1.1)]
 for j in range(10):
  x=122+j*3.4;y=521+max(0,(j-2))*1.65;cuffs+=[path(f'M{x} {y} q-1 8 -6 18','none','#746976',.65)]
 cuff=sprite(prefix+'Cuff',group(cuffs),(107 if not side else 481,513,62,50),8,8)
 # Real glove cut following the sleeve-mouth diagonal. Complete its concealed wrist with a painted cap.
 x0=90 if not side else 482;x1=166 if not side else 562;y0,y1=526,614
 tex=body[y0:y1,x0:x1].copy();yy,xx=np.indices(tex.shape[:2]);xx+=x0;yy+=y0
 ax=649-xx if side else xx
 tex[:,:,3]=np.where((yy>=.47*(ax-116)+540)&(ax<159),tex[:,:,3],0)
 cap=render(group([path('M116 543 Q118 530 127 528 Q137 526 149 537 L151 551 Q145 562 135 561 Z','#473e49')]),(x0,y0,x1-x0,y1-y0))
 img=Image.alpha_composite(Image.fromarray(cap),Image.fromarray(tex))
 glove=sprite(prefix+'Glove',np.array(img),(x0,y0,x1-x0,y1-y0),9,10)
 # Paint with the original fabric's broad fold lighting, not a solid vector fill:
 # only sample same-palette, known unoccluded sleeve regions. Feather everywhere.
 n,sv,(sx,sy,sw,sh),gx,gy=sleeve
 yy,xx=np.indices((sh,sw));yy+=sy;xx+=sx
 raw=im[yy,xx].astype(float);src=sv[:,:,:3].astype(float)
 ax=649-xx if side else xx
 hairlo=np.interp(yy,rows[:,0],rows[:,1]);hairhi=np.interp(yy,rows[:,0],rows[:,2])
 # Neither pink hair nor blue dye nor coat outlines may enter sleeve paint.
 clear=((ax<hairlo-5)|(ax>hairhi+5))&(a[yy,xx]>.98)
 match=((src[:,:,0]>170)&(raw[:,:,0]>169)&(raw[:,:,0]-raw[:,:,1]<48))|((src[:,:,0]<140)&(raw[:,:,0]<124))
 weight=cv2.GaussianBlur((clear&match).astype('float32'),(0,0),2)
 rr=cv2.bilateralFilter(raw.astype('uint8'),7,24,5).astype(float)
 amt=(.50*weight*clear*match)[:,:,None]
 sv[:,:,:3]=np.clip(src*(1-amt)+rr*amt,0,255)
 return [glove,sleeve,cuff]
def clean_coat():
 # One continuous coat side under each sleeve. New underarm/cap follows garment seam.
 ys=[298,310,320,337,353,371,386,405,430,460,490,510,537,564,590,610,625]
 xs=[242,241,241,245,248,249,246,242,232,222,219,214,208,201,196,193,193]
 for side in range(2):
  for y in range(307,615):
   edge=float(np.interp(y,ys,xs));oldedge=214 if y<543 else edge
   for x in range(80,251):
    q=(649-x if side else x)
    if x<edge-1:body[y,q,3]=0
    elif x<edge+4 and y<541:
     t=clip(x-edge+.65);pix=body[y,q].copy()
     col=im[y,(649-int(edge+7) if side else int(edge+7))].astype(float)
     if 362<y and col.max()>170:col=np.array([75,72,89])
     if y<365:col=np.array([239,216,204])
     if x<edge+1.2:col=col*.79
     body[y,q,:3]=col;body[y,q,3]=round(255*t)
def garments():
 shapes=[]; yy,xx=np.indices(body.shape[:2])
 # Paint new navy backing below the detachable pocket; do not copy its old pixels.
 # Complete the coat behind the independent pocket, including the old flap
 # top, left piping, metal ring and tip of the strap. Interpolate actual wool
 # pigments vertically from unoccluded rows above and below its silhouette.
 # The old flap sticks past the side seam: paint COLOR and COVERAGE separately.
 Y,X=np.indices(body.shape[:2],dtype=float)
 mx=np.clip(np.rint(X),0,572).astype(int)
 top=486.0+.22*(X-366);bottom=598+.20*(X-365)
 # Clean donors: follow the local fall of the fabric instead of borrowing
 # sleeve, bag leather or the white background to the right.
 left=np.interp(Y.ravel(),[484,520,557,606,614],[363,363,361,361,363]).reshape(Y.shape)
 t=np.clip((Y-top)/(bottom-top),0,1)
 xu=np.minimum(mx,np.maximum(361,416-.035*(Y-487))).astype(int)
 yu=np.rint(481+.16*(xu-366)).astype(int);yl=np.rint(610+.10*(mx-366)).astype(int)
 # The lower reference narrows into the waistband. Beyond x=432 that
 # reference is paper, not wool; do not lift that fringe into the new face.
 below=im[yl,np.minimum(mx,432)].astype(float);above=im[yu,xu].astype(float)
 col=above*(1-t[:,:,None])+below*t[:,:,None]
 # The silhouette crosses actual sleeve, then paper: continue the visible
 # jacket contour smoothly across the old protruding grey fastening.
 contour=np.interp(Y.ravel(),[483,496,500,507,520,534,541,552,570,595,608,615],
                   [430,431.5,432.4,433.2,434.8,436.4,437.2,440.3,445,450,447,442]).reshape(Y.shape)
 d=contour-X;rim=np.exp(-((d-.25)/1.6)**2)
 col*=1-.15*rim[:,:,None]
 # Fill only the pocket outline itself, not the whole strip to its right.
 # In particular keep the approved exposed lower outer edge and its shading.
 right=np.interp(Y.ravel(),[482,490,498,508,525,538,545,575,600,610,617],
                 [382,402,431,444,446,446,444,443.5,444.1,442,439]).reshape(Y.shape)
 zone=(Y>=top-3)&(Y<bottom+3)&(X>=left-2)&(X<455)
 w=np.clip((Y-top+3)/4,0,1)*np.clip((bottom+3-Y)/4,0,1)*np.clip((X-left+2)/3,0,1)*np.clip((right+2-X)/3,0,1)
 keep=body[:,:,3].copy();newa=np.clip(d+.5,0,1)*255
 body[zone,:3]=np.rint(body[zone,:3]*(1-w[zone,None])+col[zone]*w[zone,None])
 body[zone,3]=np.rint(keep[zone]*(1-w[zone])+newa[zone]*w[zone])
 # Lower front coat panels: reconstruct the under-shirt, waist and trouser fabric up to each opening.
 for side in range(2):
  inner=np.interp(yy,[421,502,570,637,646],[301,301,301,301,299]) if not side else np.interp(yy,[421,500,571,641,651],[344,343,342,342,343])
  bottom=np.interp(xx,[193,205,223,260,283,301],[634,650,655,649,648,643]) if not side else np.interp(xx,[341,365,396,423,436,450],[647,650,653,657,652,642])
  garment=im.astype(float)
  navy=(garment[:,:,2]>garment[:,:,0]-7)&(garment[:,:,0]<145)
  # Consume the complete connected dark hem contour; never leave tips on the pants below it.
  hemline=np.empty(573)
  for cx in range(573):
   hit=np.where(navy[610:670,cx]&(a[610:670,cx]>.15))[0]
   hemline[cx]=(610+hit[-1]+1 if len(hit) else bottom[0,cx])
  bottom=np.maximum(bottom,hemline[None,:])
  inside=(yy>=425)&(yy<=bottom)&((xx<=inner) if not side else (xx>=inner));tex=body.copy();tex[:,:,3][~inside]=0
  shapes.append(cropart(['L hem','R hem'][side],tex,13))
  edge=np.interp(yy,[425,525,570,612,660],[246,235,226,229,230]) if not side else np.interp(yy,[425,525,570,612,660],[402,410,418,421,423])
  reveal=inside & ((xx>edge) if not side else (xx<edge)); body[inside,3]=0
  for y in range(425,658):
   row=np.where(reveal[y])[0]
   if not len(row):continue
   if y<562:color=im[y,321].astype(float)
   else:color=im[min(775,y+64),270 if not side else 383].astype(float)*.9
   body[y,row,:3]=np.clip(color,0,255);body[y,row,3]=255
   if y>600:
    # Continue the visible trouser pleats upwards in source coordinates, not as a flat belt.
    for xi in row:
     xi2=min(410,max(237,xi))
     body[y,xi,:3]=im[687,xi2]
 # A complete independent pocket face, with real dark fabric behind it and a metal pivot.
 pocket='''<defs><linearGradient id="bag" x2=".9" y2="1"><stop stop-color="#8d9eaf"/><stop offset=".63" stop-color="#738295"/><stop offset="1" stop-color="#5c687c"/></linearGradient></defs>'''
 pocket+=''.join([path('M370 493 Q399 497 428 508 L431 597 Q402 594 371 586 Z','url(#bag)','#484b5b',1.4),path('M372 495 Q402 499 427 508 L429 533 Q425 536 418 534 L379 526 Q374 524 373 519 Z','#899aaa','#586272',1),path('M375 529 L375 582 Q402 589 427 592','none','#a0a9b4',.9),path('M375 497 Q398 500 425 510','none','#b1bac2',1),'<circle cx="421" cy="528" r="3.3" fill="#c1a284" stroke="#534b48"/><circle cx="421" cy="528" r="1.4" fill="#534b48"/>'])
 shapes.append(sprite('Pocket',pocket,(366,488,71,116)))
 loop=path('M421 529 C419 532 418 539 420 541 Q426 544 427 539 L425 531 Q424 528 423 529','none','#594d4c',2.8)+path('M421 529 C419 533 419 539 421 540 Q426 542 426 538 L424 532','none','#d3b098',1.3)
 shapes.append(sprite('Ring',loop,(414,523,18,25),4,6))
 tag=path('M420 541 L426 541 Q428 553 432 576 L423 578 Q421 562 420 541 Z','#e49b91','#865f60',1)+path('M422 544 L424 544 L429 573 L425 574 Z','#f5b6a5')+path('M423 569 L429 564 L430 568 L424 574 Z','#f5d8c7')
 shapes.append(sprite('Ribbon',tag,(415,535,22,49),5,12))
 return shapes
def split_eyes(eyes):
 out=[]
 for i,(nm,tex,box,xs,ys) in enumerate(eyes):
  left=i==0;cx=296 if left else 358;cy=207
  shape='M279.7 202.2 C283 194.2 294 192.5 302.3 197 C307.6 200 309.5 206 307 214 Q304 220 297 220 Q286 222 281.8 214 Q278.4 209 279.7 202.2 Z' if left else 'M344.5 201.8 C348.2 194.1 359.5 192.6 366 197 Q371.6 201 371 209 Q368.2 218.5 362 219.5 Q353 221 347.7 216 Q343.2 210 344.5 201.8 Z'
  aper=render(path(shape,'#fff9f3'),box)
  base=Image.fromarray(tex);base.alpha_composite(Image.fromarray(aper));out+=[sprite(nm+' surround',np.array(base),box,6,6),sprite(nm+' white',aper,box,6,6)]
  # Repaint iris sides/top behind the upper lash. Reuse source interior colour and specular reflection.
  ib=(cx-14,cy-17,28,32)
  iris=render('<defs><linearGradient id="i" x2=".25" y2="1"><stop stop-color="#344468"/><stop offset=".43" stop-color="#507ca8"/><stop offset="1" stop-color="#a1d6e5"/></linearGradient></defs>'+f'<ellipse cx="{cx}" cy="{cy-.5}" rx="10.7" ry="13.9" fill="url(#i)" stroke="#526782" stroke-width="1"/>',ib)
  Y,X=np.indices(iris.shape[:2]);X+=ib[0];Y+=ib[1]
  rr=((X-cx)/10.)**2+((Y-cy)/13)**2
  inside=(rr<.96)&(Y>=196)&(Y<219);iris[:,:,:3][inside]=im[Y[inside],X[inside]]
  out.append(sprite(nm+' iris',iris,ib,6,6))
 return out
