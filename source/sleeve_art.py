# Each garment panel is drawn in the approved neutral painting's coordinate system.
# Body-side yoke covers the sleeve head; its edge is an actual diagonal garment
# seam, NOT a contour stroke describing a cylinder pasted onto the upper arm.
def _weave_side(right):
 tr='translate(649 0) scale(-1 1)' if right else 'translate(0 0)'
 box=(108 if not right else 649-286,299,178,256)
 def draw(svg):return render(_gdefs+f'<g transform="{tr}">'+svg+'</g>',box)
 outline='M238 320 Q254 314 265 328 Q272 340 267 360 C262 380 253 407 245 427 C236 455 223 482 213 506 C211 520 210 528 201 534 Q191 540 180 541 Q174 549 160 545 Q144 541 129 531 Q121 531 116 520 Q111 512 119 505 L123 499 Q119 492 120 480 Q119 472 129 464 C142 453 161 437 168 428 C181 407 194 386 206 372 C213 359 216 353 219 347 Q230 327 238 320 Z'
 cream='M238 320 Q251 314 265 326 Q232 337 226 356 C221 378 222 401 217 419 Q211 428 202 435 C191 448 185 455 177 463 Q165 478 158 487 Q154 494 158 508 Q163 517 157 524 L154 531 Q140 531 128 528 Q120 530 116 520 Q111 512 119 505 L123 499 Q119 491 120 480 Q119 472 129 464 C142 453 161 437 168 428 C181 407 194 386 206 372 C213 359 216 353 219 347 Q230 327 238 320 Z'
 fold=path(outline,'url(#gn)','#524b59',1.05)+path(cream,'url(#gi)','#a48b8b',.88)
 # Large light volumes before narrow folds. The light break follows gravity
 # near the elbow; navy tension tapers into the armpit rather than a cap band.
 fold+=path('M200 382 Q204 380 213 371 Q209 380 204 388 Q197 395 188 407 Q191 398 200 382 Z','#fbe6d9')
 fold+=path('M202 391 C195 405 188 412 183 416 Q191 408 203 401 Q212 397 214 391 Q208 395 202 391 Z','#e9cdbf')
 fold+=path('M168 427 C181 419 194 420 202 425 C194 426 186 428 177 435 L163 443 Q167 437 168 427 Z','#e4c8bb')
 fold+=path('M172 427 Q182 418 192 417 Q185 424 178 426 Z','#f8e1d3')
 fold+=path('M121 480 C122 470 133 464 141 457 Q132 469 129 479 Q127 485 129 494 Z','#fff0df')
 fold+=path('M123 499 Q131 498 137 501 C133 496 130 491 129 488 Q128 482 134 485 Q144 487 156 501 Q160 509 159 513 C149 511 141 506 134 505 Z','#d6bab0')
 fold+=path('M116 511 Q122 506 132 507 C138 508 146 516 151 520 Q137 513 132 513 Q124 513 118 517 Z','#fde8d8')
 fold+=path('M168 526 C161 520 158 507 160 498 Q161 490 166 485 Q164 494 165 502 Q169 515 174 521 Z','#393744')
 fold+=path('M201 525 Q203 513 206 507 Q200 517 195 523 Q186 531 181 540 Q194 537 201 525 Z','#363341')
 fold+=path('M223 406 C225 395 235 379 239 370 Q236 382 233 395 C230 406 226 419 219 426 Z','#4e4a5e')
 fold+=path('M242 391 C235 414 232 436 229 446 Q221 463 214 470 C221 449 224 431 229 414 Z','#3c3a4c')
 fold+=path('M174 465 C181 452 194 443 201 434 Q196 446 186 458 Q176 469 167 479 Z','#555163')
 sleeve=draw(fold); yy,xx=np.indices(sleeve.shape[:2]);xx+=box[0];yy+=box[1]
 # Preserve real cloth in unoccluded regions. Read exact source colors, not a
 # texture/noise preset. Paint fills only the missing strip behind the hair.
 raw=im[yy,xx,:3].astype(float); orig=sleeve[:,:,:3].astype(float)
 colx=649-xx if right else xx
 lo=np.interp(yy,rows[:,0],rows[:,1]);hi=np.interp(yy,rows[:,0],rows[:,2])
 broaden=6 if right else 2
 safe=np.maximum(lo-colx,colx-hi)-broaden
 # Dark and light cloth are separate materials: do not pull glove, hair, or
 # the torso's zipper into the sleeve. Deliberately retain real brush variation.
 r,g,b=np.moveaxis(raw,-1,0)
 cloth=((r>167)&(r-g<42)&(g-b<37)&(orig[:,:,0]>155))|((b>r-3)&(r<129)&(orig[:,:,0]<143))
 inside=(a[yy,xx]>.985)&(safe>0)&cloth&(yy>336)&(yy<535)&(colx<np.interp(yy,[299,340,375,399,440,500,545],[255,260,249,246,231,210,173]))
 wt=np.clip(cv2.distanceTransform(inside.astype('uint8'),cv2.DIST_L2,5)/5,0,1)
 sleeve[:,:,:3]=np.clip(orig+(raw-orig)*wt[:,:,None],0,255).astype('uint8')
 # Exact neutral yoke on top: collar-to-drop-shoulder cut, point, and the soft
 # casting of the neck shadow all belong to the body, not the arm roll.
 # Include a few navy pixels along the pipe to retain the source line's envelope.
 yoke='M241 308 C248 308 266 310 278 324 Q282 343 287 370 L278 373 Q267 370 259 377 Q251 381 249 392 C246 388 239 377 233 370 C228 363 221 357 215 354 Q218 344 225 334 Q230 324 241 308 Z'
 ym=draw(path(yoke,'white')); fa=ym[:,:,3].astype(float)/255
 # The real yoke is unoccluded except for a slim piece under the back collar.
 # Smooth overlap into the source torso on the inner side, never feather the
 # actual curved sleeve/shoulder seam (bottom of yoke).
 # Original row gives outside silhouette; reject beige background and hair
 # outboard of the collar. A lower feather on the navy interior prevents the
 # two halves of the dark folds from creating a patch border.
 outer=np.interp(yy,[296,304,311,315,321,330,339,350,355,365],[246,245,242,240,235,229,223,217,215,211])
 fa*=np.clip(colx-outer+.75,0,1)
 fa*=np.clip((291-colx)/7,0,1)
 # Bury the sleeve head several pixels below the yoke silhouette: hiding a
 # parallel sleeve outline by matching colors fails as soon as the arm lifts.
 # Move ONLY the hidden cut, keep a generous continuous overlap behind the seam.
 cutter=np.interp(yy,[305,318,331,340,345,349,351,355,363,380],[250,241,232,226,222.7,219.9,218.3,214,206,196])
 # Hide parallel proximal outline within the body yoke; the mask shrinks to
 # nothing just as the visible seam meets the continuing sleeve contour.
 sw=np.clip((356-yy)/6,0,1)
 sleeve[:,:,3]=np.round(sleeve[:,:,3]*(1-sw+sw*np.clip(colx-cutter+.6,0,1))).astype('uint8')
 ym[:,:,:3]=raw.astype('uint8');ym[:,:,3]=np.round(255*fa).astype('uint8')
 name=('R ' if right else 'L ')
 def sp(n,img,step=7):
  Y,X=np.where(img[:,:,3]>0);x1=max(0,X.min()-1);x2=min(img.shape[1],X.max()+2);y1=max(0,Y.min()-1);y2=min(img.shape[0],Y.max()+2)
  bb=(int(box[0]+x1),int(box[1]+y1),int(x2-x1),int(y2-y1));return sprite(n,img[y1:y2,x1:x2].copy(),bb,1+math.ceil(bb[2]/step),1+math.ceil(bb[3]/step))
 return sp(name+'Sleeve',sleeve),sp(name+'yoke',ym,9)
