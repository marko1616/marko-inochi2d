def separate_head():
 # Lower border traces the visible bob, ear-side nape, cheek tufts and the jaw.
 # Critically: the little background triangle between forelock and collar is NOT a head pixel.
 d='M0 0 H573 V248 L427 248 Q416 260 408 261 Q410 256 412 251 Q403 265 396 269 L399 259 Q389 268 379 275 Q369 278 357 283 Q361 273 370 262 Q362 266 351 266 L358 259 Q350 261 344 260 Q339 259 336 261 Q327 266 321 263 Q313 261 306 257 Q298 263 289 261 Q282 261 278 256 Q286 268 290 281 Q280 274 274 271 Q265 266 258 257 L260 263 Q251 260 244 255 Q237 254 232 249 Q217 254 207 249 L0 249 Z'
 m=mask(d);head=body[:302].copy();head[:,:,3]=np.minimum(head[:,:,3],m)
 # Most of the diffuse dark nape shadow is hair, but skin below chin is not.
 # Neck and back collar are painted continuously, including areas occluded at rest.
 defs='<defs><linearGradient id="neck" x1="0" x2=".18" y2="1"><stop stop-color="#b77975"/><stop offset=".47" stop-color="#da9d90"/><stop offset=".88" stop-color="#f6c8b6"/><stop offset="1" stop-color="#ffe0cc"/></linearGradient><linearGradient id="lining" x2=".6" y2="1"><stop stop-color="#73646a"/><stop offset=".45" stop-color="#4c4655"/><stop offset="1" stop-color="#3b3949"/></linearGradient></defs>'
 collar=defs+path('M248 280 Q248 264 254 256 Q265 247 303 245 L353 245 Q386 246 398 255 Q405 262 406 279 L411 310 L244 310 Z','url(#lining)','#675966',1)+path('M251 265 Q261 255 278 254 Q266 257 252 270 Z','#978183')+path('M399 266 Q390 256 376 254 Q390 259 401 270 Z','#978183')+path('M252 272 Q266 260 281 262 L274 281 L249 288 Z','#373748')+path('M398 273 Q385 261 368 262 L375 282 L404 287 Z','#393947')
 neck=defs+path('M309 233 L342 233 Q341 252 342 271 Q342 277 350 280 L363 284 Q363 300 328 302 Q293 303 286 286 L302 279 Q309 277 309 270 Z','url(#neck)','#ad7a75',.65)
 # Neck and collar behind motion area are permanent static layers in the torso;
 # no head-angle/tilt bindings target the torso or neck.
 under=Image.fromarray(render(collar,(0,0,573,308)))
 under.alpha_composite(Image.fromarray(render(neck,(0,0,573,308))))
 rep=np.array(under)
 for y in range(297):
  t=clip((297-y)/12);body[y]=np.round(rep[y]*t+body[y]*(1-t)).astype('uint8')
 # Explicit nape bridges: wide at the crown, narrowing into the long strand. No exposed horizontal slice.
 root=[]
 for side in range(2):
  tr='translate(649 0) scale(-1 1)' if side else 'translate(0 0)'
  ink=defs+f'<g transform="{tr}">'+path('M244 229 Q253 231 262 240 C255 250 253 257 249 269 Q245 282 238 292 Q241 282 240 280 Q232 289 229 291 C237 275 238 264 237 255 Q235 245 244 229 Z','#eab0a5','#af797d',.75)+path('M243 243 Q250 244 254 240 Q248 253 248 261 Q246 273 239 283 Q246 265 243 257 Z','#f8cbbd')+path('M242 250 Q244 264 238 277 L233 286 Q236 275 237 264 Z','#b9abc4')+'</g>'
  root.append(sprite(('R' if side else 'L')+' nape bridge',ink,(225 if not side else 383,225,42,73),6,10))
 for k,(nm,ar,box,xs,ys) in enumerate(root):
  y=np.arange(box[1],box[1]+box[3]);w=np.clip((291-y)/23,0,1);ar[:,:,3]=np.round(ar[:,:,3]*w[:,None])
 return cropart('Head base',head,6),root

def head_delta(name,x,y,n):
 hd=n in ('Rear bob','Scalp','Face paint','Brows and closed lids') or n.startswith(('Fringe','Cheek','Outer','Ear ','Eye ')); lock=' lock ' in n or 'nape bridge' in n
 if not hd and not lock:return (0,0)
 rootwt=clip((383-y)/114) if lock else 1
 if name=='Head tilt':
  return (-(y-260)*.10,(x-326)*.10)
 if name=='Head yaw':
  # Relief map is continuous at feature boundaries: nose/chin move farther than
  # temples, far-side eye and cheek compress, ears sit on the rear plane.
  u=(x-326)/112;v=(y-205)/108
  relief=math.exp(-1.05*u*u-1.35*v*v)
  xx=3+15.5*relief-3.4*min(1,u*u)
  if n.startswith('Fringe'):xx+=1.1*clip((y-112)/80)
  if 'Cheek' in n:xx-=.65
  if lock:xx=4.1
  return (rootwt*xx,rootwt*3.0*u*math.exp(-.8*v*v))
 if name=='Head pitch':
  rel=math.exp(-((x-326)/99)**2-((y-212)/91)**2)
  # Project a rounded sagittal surface. Brow/forehead approach the camera
  # before the chin does; the face below the eye recedes towards the neck.
  # Common continuous field keeps brows, lids, pupils and paint registered.
  depth=float(np.interp(y,[57,90,124,163,178,189,215,230,244,264,288],
                          [-9,-4,1,7,10,11,7.4,8.0,4.0,-1.5,-3.5]))
  side=math.exp(-((x-326)/91)**2)
  if lock:depth=1.7
  return (rootwt*(x-326)*.023*rel,rootwt*(1.2+depth*(.28+.72*side)))
 return (0,0)
