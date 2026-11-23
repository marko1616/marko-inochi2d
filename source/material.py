def refine_material(item):
 """Paint tonal planes in asset-local coordinates; never import background/clothing into a lock.
 Leaves the old silhouette/mesh bounds, pivot and independent layer alpha untouched."""
 from PIL import Image
 import numpy as np
 name,old,box,xs,ys=item;x,y,w,h=box
 if name=='Pocket':
  # The actual construction is a folded, seamed fabric pouch, not a flat rectangular badge.
  # Dominant highlights come from upper left, like the source coat. Right slit and grommet
  # obey the separately animated ring/tag attachment, which isn't repainted in this layer.
  defs='''<defs>
   <linearGradient id="gusset" x2="1" y2=".26"><stop stop-color="#3e4858"/><stop offset=".40" stop-color="#58687c"/><stop offset=".78" stop-color="#8a97a6"/><stop offset="1" stop-color="#637589"/></linearGradient>
   <linearGradient id="face" x2="1" y2=".8"><stop stop-color="#99a9b7"/><stop offset=".23" stop-color="#8798aa"/><stop offset=".63" stop-color="#788a9d"/><stop offset="1" stop-color="#586b80"/></linearGradient>
   <linearGradient id="flap" x2=".85" y2="1"><stop stop-color="#a7b4bf"/><stop offset=".27" stop-color="#8a9bad"/><stop offset=".66" stop-color="#7d8fa3"/><stop offset="1" stop-color="#708093"/></linearGradient>
   <linearGradient id="diagonal" x1="0" y1="1" x2=".75" y2=".5"><stop stop-color="#637589" stop-opacity=".10"/><stop offset="1" stop-color="#4e6075" stop-opacity=".48"/></linearGradient>
  </defs>'''
  def P(d,fill,stroke=None,w=1):return '<path d="'+d+'" fill="'+fill+'"'+(f' stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if stroke else '')+'/>'
  art=defs+P('M370 493 Q399 497 428 508 L431 597 Q402 594 371 586 Z','url(#gusset)','#444c5b',1.3)
  art+=P('M375 511 Q398 506 426 512 L430 595 Q399 590 374 585 Z','url(#face)')
  art+=P('M375 526 C383 541 400 560 407 585 Q410 589 427 593 L429 540 Z','url(#diagonal)')
  art+=P('M375 520 Q380 523 426 530 L427 541 Q419 539 412 537 Q392 534 382 531 Q377 530 375 527 Z','#56697c')
  art+=P('M372 494 Q395 497 413 502 Q424 505 427 509 L429 533 Q429 536 424 535 L380 526 Q374 525 373 519 Z','url(#flap)','#586778',1)
  art+=P('M374 495 Q393 498 406 501 Q389 499 376 496 L377 509 Q375 504 374 495 Z','#c1cbd0')
  art+=P('M378 524 Q391 527 408 530 Q422 534 427 533.7','none','#91a2b0',.85)
  art+=P('M374 530 Q374 555 374.5 579 Q375 583 377 583.6 Q397 589 424 591.5','none','#a4aeb5',.75)
  art+=P('M374 585 Q385 589 403 591.5 L429.5 595','none','#505f72',1)
  art+=P('M426 542.5 L428 584 Q428.5 590 428 592','none','#6a7b8c',.68)
  art+='<ellipse cx="421" cy="528" rx="3.3" ry="3.8" transform="rotate(-18 421 528)" fill="#64585a"/><ellipse cx="420.8" cy="527.7" rx="2.75" ry="3" fill="#b7a185"/><ellipse cx="421.3" cy="528.2" rx="1.63" ry="1.85" fill="#4b444b"/>'
  art+=P('M419.1 526.7 Q419.7 525.3 421 525.25','none','#dfc7a6',.65)
  a=render(art,box)
  a[:,:,3]=old[:,:,3]
  return name,a,box,xs,ys
 if ' lock ' not in name:return item
 # A lock is shaded across its ribbon, not by vertical stripes in image coordinates.
 # Compute the same Hermite guide as the actual linework, at subpixel resolution.
 S=3
 keys=np.array([[252,246,8],[280,240,10],[309,222,10],[340,192,10],[369,162,9],[391,161,9],[414,189,8],[438,204,7],[458,199,6],[482,178,4.4],[504,177,3.3],[528,191,1.6],[548,199,.12]],float)
 yy,xx=np.indices((h*S,w*S));yy=y+(yy+.5)/S;xx=x+(xx+.5)/S
 seg=np.clip(np.searchsorted(keys[1:,0],yy),0,len(keys)-2);dy=np.diff(keys[:,0])[seg];v=np.clip((yy-keys[seg,0])/dy,0,1)
 def herm(j):
  k=keys[:,j];m=np.gradient(k,keys[:,0]);return (2*v**3-3*v**2+1)*k[seg]+(v**3-2*v**2+v)*dy*m[seg]+(-2*v**3+3*v**2)*k[seg+1]+(v**3-v**2)*dy*m[seg+1]
 guide=herm(1);width=herm(2);t=np.clip((yy-252)/296,0,1);side=1 if name.startswith('L') else -1
 if side<0:guide=649-guide+7*np.sin(t*8.3)*np.sin(t*np.pi)
 width*=np.clip((yy-251)/12,.001,1.)
 if name.endswith('Under'):guide+=side*22*np.sin(t*np.pi*3.2)*np.sin(np.pi*t);width*=.78
 if name.endswith('Wisp'):guide-=side*21*np.sin(t*np.pi*2.5)*np.sin(np.pi*t);width*=.17
 u=np.clip((xx-guide)/(side*np.maximum(width,.15)),-1,1); C=np.zeros((h*S,w*S,3),float)
 def base(rgb):C[:]=np.array(rgb)
 def wash(rgb,amount):
  b=np.clip(amount,0,1)[:,:,None];C[:]=C*(1-b)+np.array(rgb)*b
 def G(x,m,s):return np.exp(-((x-m)/s)**2)
 def smoothstep(a,b,x):
  v=np.clip((x-a)/(b-a),0,1);return v*v*(3-2*v)
 turn=np.sin(np.pi*(3.7*t+0.06*side))
 # one main pearl plane, one reflected peach plane, occlusion only at folds/root.
 if name.endswith('Main'):
  base([247,199,187])
  lobe=-.32+.37*turn
  wash([255,224,207],.74*G(u,lobe,.91))
  wash([255,237,222],(.24+.38*(G(t,.16,.11)+G(t,.43,.065)+G(t,.75,.05)))*G(u,lobe-.16,.37))
  shadow=.4+.21*turn
  wash([211,143,139],.65*smoothstep(shadow-0.25,shadow+.46,u))
  wash([231,165,152],.34*G(u,.6+.12*turn,.3))
  wash([184,131,140],.42*G(t,.38,.065)*G(u,.56,.72)+.28*G(t,.645,.035)*G(u,-.13,.8))
  # Fine inner fibre only where a curling plane catches key light; it tapers out,
  # unlike a permanently white pinstripe down the length of the lock.
  wash([255,239,218],(.61*G(t,.27,.065)+.51*G(t,.61,.062))*G(u,-.51+.30*turn,.10))
  wash([233,166,155],.34*G(u,-.78,.22))
  # Tapered split planes (wider than a hairline at full-body sampling). Their
  # two converging curves suggest fibrous layers without spraying stray dashes.
  fold=.05+.47*np.sin(4.25*np.pi*t+.65)
  wash([203,135,134],(.46*G(t,.20,.115)+.45*G(t,.50,.09)+.39*G(t,.80,.075))*G(u,fold,.13))
  wash([255,229,211],(.75*G(t,.23,.09)+.81*G(t,.52,.073)+.55*G(t,.815,.068))*G(u,fold-.17,.12))
  wash([255,238,222],(.61*G(t,.105,.062)+.47*G(t,.37,.05))*G(u,-.37-.19*np.cos(6*t),.21))
 elif name.endswith('Under'):
  base([219,159,154]);wash([246,200,186],.78*G(u,-.1+.32*turn,.84))
  # A blue-violet dye section with a lit edge and cool occluded edge; vanishes softly toward tip.
  dye=.18+.68*(1-t**2);sp=-.18-.22*turn
  band=1-smoothstep(.4,.55,np.abs(u-sp))
  wash([153,145,175],band*dye);wash([196,193,214],band*.79*G(u,sp-.16,.28))
  wash([255,223,201],.38*G(u,-.60,.19)*G(t,.42,.15))
 else:
  base([222,159,151]);wash([251,211,192],.74*G(u,-.21+.19*turn,.82));wash([237,186,174],.5*G(t,.67,.14))
 # Soft, warm rim and a quiet shadow below the short bob.
 rim=smoothstep(.77,.985,np.abs(u))
 wash([176,119,121],(.47+.24*(u>0))*rim)
 wash([169,120,127],.30*G(t,.018,.063))
 pix=np.array(Image.fromarray(np.round(C).clip(0,255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS))
 ar=old.copy();ar[:,:,:3]=pix
 return name,ar,box,xs,ys
