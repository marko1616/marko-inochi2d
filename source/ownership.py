exec(Path('crown_paint.py').read_text())
def new_parts(oldhead):
 _,tex,(x,y,w,h),_,_=oldhead
 src=np.zeros((302,573,4),'uint8');src[y:y+h,x:x+w]=tex
 M=lambda d:mask(d).astype(float)/255
 defs='<defs><radialGradient id="s" cx=".45" cy=".4" r=".7"><stop stop-color="#ffead9"/><stop offset=".71" stop-color="#ffddca"/><stop offset="1" stop-color="#edbaad"/></radialGradient><linearGradient id="b" x2=".28" y2="1"><stop stop-color="#f6c7b7"/><stop offset=".65" stop-color="#dda59c"/><stop offset="1" stop-color="#b47978"/></linearGradient></defs>'
 # One complete silhouette; the lower-face painting fades into it rather than
 # having a horizontal edge across the forehead. No hair sample is used here.
 skull='M326 94 C367 94 394 128 395 165 C396 192 386 219 365 242 Q348 257 327 263 Q299 258 279 239 C258 218 254 190 257 162 C261 122 287 94 326 94 Z'
 scalp=sprite('Scalp',defs+path(skull,'url(#s)','#bb8983',1),(250,89,152,179),21,23)
 sx,sy,sw,sh=scalp[2];ar=scalp[1].copy();Y,X=np.indices((sh,sw));Y+=sy;X+=sx
 # Local face pigments plus nose, lips from unobstructed original, not the fringe/eye rectangles.
 blend=np.exp(-((X-326)/30.)**6-((Y-233)/17.)**6)
 blend*=np.clip((Y-220)/5,0,1)
 rgb=ar[:,:,:3]*(1-blend[:,:,None])+im[Y,X]*blend[:,:,None]
 for cx in [286,365]:
  k=(.27*np.exp(-((X-cx)/14.)**2-((Y-224)/7.)**2))[:,:,None];rgb=rgb*(1-k)+np.array([252,172,167])*k
 ar[:,:,:3]=rgb;ar[:,:,3]=np.round(ar[:,:,3]*np.clip((Y-156)/26,0,1))
 face=sprite('Face paint',ar,scalp[2],21,23)
 brows=path('M277 183 Q289 174 304 179 Q293 176 278 184 Z','#bc8a86')+path('M347 179 Q362 174 375 183 L374 184 Q362 178 347 180 Z','#bc8a86')
 # Blink lash located on face backing as in the original rig.
 for cx in [291,360]: brows+=path(f'M{cx-12} 212 q9 8 24 1 q-12 9 -24 -1 Z','#70484b')
 brows=sprite('Brows and closed lids',brows,(267,169,117,56),14,8)
 # Rear volume is complete under the skull; no eye, nose or jaw pixels.
 bob='M323 103 C375 100 420 138 425 186 Q427 215 444 221 Q434 225 423 219 Q433 237 419 253 Q425 239 419 235 C410 256 393 265 377 266 Q383 258 382 246 C377 256 364 266 346 265 Q357 262 360 258 C351 263 346 261 337 258 Q326 255 314 259 C309 261 301 264 294 262 Q298 265 306 266 C286 268 271 257 264 246 Q264 254 269 258 Q250 251 240 240 Q235 253 239 258 C224 252 220 234 228 216 Q219 227 209 224 Q227 202 230 169 C241 139 279 106 323 103 Z'
 # The hidden nape is a rounded volume of *hair*, not exposed scalp. Build a
 # complete directional paint pass; front locks will reveal different subsets
 # as head-turn parallax changes. SVG clip retains the rear silhouette exactly.
 ndefs=defs+"""<defs><clipPath id="bobclip"><path d="%s"/></clipPath>
 <linearGradient id="deep" x1=".1" y1=".22" x2=".89" y2=".92"><stop stop-color="#c08788"/><stop offset=".38" stop-color="#a57176"/><stop offset=".71" stop-color="#ae7b7b"/><stop offset="1" stop-color="#bb8582"/></linearGradient>
 <linearGradient id="fil" x1="0" y1="0" x2=".82" y2=".94"><stop stop-color="#cc9590"/><stop offset=".37" stop-color="#c48e88"/><stop offset=".8" stop-color="#dfaaa0"/><stop offset="1" stop-color="#e9b6ab"/></linearGradient>
 </defs>"""%bob
 nape=''
 for mirrored in (0,1):
  tr='translate(650 0) scale(-1 1)' if mirrored else ''
  nape+=f'<g transform="{tr}">'+path('M258 217 C273 223 294 223 308 240 Q317 251 325 258 Q310 266 296 267 C274 258 267 245 258 217 Z','url(#deep)')+path('M261 220 C272 239 280 254 299 263 Q285 262 276 251 Q281 256 287 257 C275 246 268 232 261 220 Z','url(#fil)')+path('M267 221 C274 235 287 253 306 259 Q292 257 281 247 C275 239 271 231 267 221 Z','#d39b93')+path('M278 222 C293 236 293 248 314 254 Q300 253 293 245 Z','#9e6f74')+path('M239 177 C250 185 266 196 283 204 C301 218 303 238 321 250 Q310 261 286 257 C260 254 244 239 238 220 Z','url(#deep)')+path('M241 191 C252 192 267 202 269 217 C271 231 280 244 295 251 C280 250 272 244 267 237 Q270 246 278 251 C258 243 252 224 249 213 Q245 201 241 191 Z','#bd8885')+path('M253 200 C259 205 260 213 263 223 C266 238 275 247 285 252 C268 247 261 237 257 224 Q255 211 253 200 Z','url(#fil)')+path('M268 195 C281 204 282 219 287 230 Q293 244 307 249 Q294 248 286 238 C277 227 277 212 268 195 Z','#a56f74')+path('M271 202 C278 211 279 224 283 231 Q287 240 293 244 Q282 239 277 225 Z','#c08c86')+path('M238 209 C244 227 251 242 264 252 C249 244 241 229 238 209 Z','#dfa79b')+path('M261 202 Q265 209 267 219 Q268 227 271 232','none','#ba827f',.48)+path('M271 231 Q277 246 287 249','none','#e1aa9e',.48)+path('M282 219 Q286 235 296 241','none','#935f69',.55)+'</g>'
 # Soft-value ribbons and sparse tapered fibers are on top of the underpaint,
 # not below it: keep them readable when the cheek moves half a strand width.
 detail=''
 for mi in (0,1):
  tr='translate(650 0) scale(-1 1)' if mi else ''
  detail+=f'<g transform="{tr}">'+path('M264.5 218 Q269 234 277.2 244 C282 250.5 290.5 256.2 300.4 259.4 Q285.5 256.8 275 243.8 Q267 231.5 264.5 218 Z','#cc938d')+path('M269.2 220 Q272.4 230.4 278.8 238.9 Q286.9 251.1 298.8 255.5 Q284.7 251 278.1 240 Q271.3 229.4 269.2 220 Z','#b17c7b')+path('M261.6 228 Q269.4 249.1 284.8 255.9 Q270.7 251.9 263.6 236.4 Z','#e1ab9f')+path('M277.7 223.5 C280.2 234.6 291 246 306.7 251.4 Q293 249.5 283.9 236.5 Z','#b07b7c')+path('M273 236 Q282.7 252.5 295.1 256.4','none','#d6a097',.44)+path('M263 224.1 Q265.7 235.4 271.3 241.7','none','#deb0a4',.45)+'</g>'
 nape+=detail
 back=sprite('Rear bob',ndefs+path(bob,'url(#b)','#ae7776',.8)+'<g clip-path="url(#bobclip)">'+nape+'</g>',(199,83,252,191),27,25)
 # Audited crown pigment and hand-completed hidden fur, in source coordinates.
 crown,cap,earout,curl=crown_study(src)
 # Trace the aperture including the spaces between bangs, rather than carrying
 # the old face as a duplicate inside the hair plate.
 opening='M270 203 Q277 181 289 158 Q297 139 300 129 Q295 158 302 180 Q307 197 316 205 Q310 194 310 188 Q320 201 339 210 Q335 203 337 197 L340 202 Q345 191 351 156 Q355 173 368 187 Q378 194 383 203 Q379 216 366 229 L375 227 Q367 245 351 255 L340 260 L327 265 L307 258 Q285 250 277 235 L275 229 Q270 225 268 218 Q277 226 285 228 Q275 217 270 203 Z'
 YY,XX=np.indices(src.shape[:2]);alpha=src[:,:,3].astype(float)*(1-M(opening))*crown
 # Remove original neck slivers, collar and paper in bottom notch.
 low=np.minimum(XX,650-XX);bottom=np.interp(low,[209,230,242,251,255,257,267,280,291,304,327],[248,257,254,260,252,253,264,274,281,260,255])
 alpha*=np.where(YY>247,np.clip(bottom-YY+.7,0,1),1)
 rgb=src[:,:,:3].astype(float);alpha[(YY>247)&((rgb[:,:,0]-rgb[:,:,2]<10)|(rgb[:,:,0]<103))]=0
 # Partition full front, including outer bob tips, into contiguous hair flow regions.
 # Seam strips hidden beneath their neighbour have painted (extended) material.
 splitY=[66,95,115,140,164,188,211,240,287]
 bounds=np.array([[280,276,263,250,244,243,244,241,240],[311,307,293,278,269,265,268,281,288],[329,324,311,305,306,311,321,316,308],[342,345,350,351,351,345,340,341,348],[364,370,382,390,392,393,387,378,362],[386,400,409,415,418,417,414,409,389]])
 names=['Outer L','Cheek L','Fringe L','Fringe center','Fringe R','Cheek R','Outer R']
 boundary=[np.interp(YY,splitY,row) for row in bounds]
 parts=[]
 for i,n in enumerate(names):
  l=boundary[i-1] if i else -1000;r=boundary[i] if i<len(bounds) else 1000
  own=(XX>=l)&(XX<r);v=cap.copy();v[:,:,3]=np.round(alpha)*own
  # Extend the right edge underneath the next strip; sample strictly inside this lock.
  if i<len(bounds):
   overlap=(XX>=r)&(XX<r+4)&(alpha>15);sample=np.maximum(0,np.ceil(r).astype(int)-1)
   ok=overlap&(alpha[YY,sample]>15)
   v[ok,:3]=cap[YY[ok],sample[ok],:3];v[ok,3]=np.minimum(alpha[ok],alpha[YY[ok],sample[ok]])
  if n=='Outer R':
   # Reconstruct this hook from the approved front plate: separate_head's
   # inherited Y=248 crop already lost its tip. The three curve returns are
   # the main jaw lock, the thin inner strand, and the curled outer strand.
   silhouette=M('M398 214 L426.5 214 Q439 218 440.6 228.0 C442.5 240.6 435.4 252.5 426.1 253.0 Q421.7 253.1 418.4 248.6 Q423.3 253.0 429.0 248.5 C435.6 243.2 434.8 234.4 428.1 228.6 Q430.2 239.8 423.35 246.4 Q426.9 237.8 424.2 232.8 Q423.0 245.2 415.0 254.6 L408.3 259.3 L399 261 Z')
   zone=(XX>=414)&(YY>=227)&(YY<=254)&(XX<452)
   # At the top and lower-left, cross over inside the old solid strand.
   t=np.clip((YY-227)/2,0,1)*np.clip((XX-414)/2,0,1)
   t*=np.clip((255-YY)/2,0,1)
   A=silhouette
   # Edge pixels in the flattened source are a mix with light paper. Undo
   # that mix with a nearby inside colour; never set a colour-based cutoff
   # globally (pale highlights inside the strand are retained).
   from scipy.ndimage import distance_transform_edt
   iy,ix=distance_transform_edt(A<.94,return_distances=False,return_indices=True)
   ink=im[:302].astype(float);bg=np.median(ink[:,463:481],axis=1)[:,None,:]
   inner=ink[iy,ix];delta=(ink-bg);ref=inner-bg
   physical=np.clip(np.sum(delta*ref,axis=2)/np.maximum(np.sum(ref*ref,axis=2),1),0,1)
   # Solid interiors are the real paint. Only the traced antialias borrows
   # contour pigment and constrains its coverage to available source contrast.
   ar=np.where(A<.94,np.minimum(A,physical),A)*own
   edge=np.minimum(1,A/.92)**2
   mixed=inner*(1-edge[:,:,None])+ink*edge[:,:,None]
   v[zone,:3]=np.rint(v[zone,:3]*(1-t[zone,None])+mixed[zone]*t[zone,None])
   v[zone,3]=np.rint(v[zone,3]*(1-t[zone])+255*ar[zone]*t[zone])
  # Tiny separated islands found below the cheek were not strands. Inspect
  # connectivity in this region only, retaining wisps connected to any lock.
  _,cc,st,_=cv2.connectedComponentsWithStats((v[:,:,3]>24).astype('uint8'))
  for tune in range(1,len(st)):
   if st[tune,1]>236 and st[tune,4]<76:
    rem=cv2.dilate((cc==tune).astype('uint8'),np.ones((3,3),'uint8'));v[rem>0,3]=0
  parts.append(cropart(n,v,6))
 # Complete the cheek-to-fringe turn under the outside corner of each eye.
 # This slim tapered overlap hides the previous angular skin-coloured wedge.
 # Brush shadows follow the parent lock from its root, never noise on skin.
 for ii in [1,5]:
  nm,arr,(bx,by,bw,bh),gx,gy=parts[ii];tr='translate(650 0) scale(-1 1)' if ii==5 else ''
  deft="""<defs><linearGradient id="ck" x1="0" x2=".76" y2="1"><stop stop-color="#dca399"/><stop offset=".43" stop-color="#f1bbad"/><stop offset=".76" stop-color="#fbd1bc"/><stop offset="1" stop-color="#e6ad9f"/></linearGradient></defs>"""
  tip=deft+f'<g transform="{tr}">'+path('M250 190 C255 191 261 200 266 209 C270 216 276 221 284.2 223.3 Q278 223.3 272 221.1 Q278.6 227.7 288.4 229.7 Q277.5 231.6 266.4 224.2 C258 218.4 253.1 205.8 250 190 Z','url(#ck)','#c48c85',.64)+path('M253 195 C259 201 260 211 268 218 Q275.4 227.3 284.8 229.2 Q273.1 228.8 265.1 221 C257 213 255 204 253 195 Z','#f7cdbb')+path('M260.1 200 C264 208 268.4 218 279.9 221.7 C270.4 218.8 264.2 212.4 260.1 200 Z','#e1a49a')+path('M258 208 C261 215 267 222.5 273.5 225.8','none','#e2ab9e',.5)+'</g>'
  hidden=Image.fromarray(render(tip,(0,0,573,302)))
  # Original paint remains over its complete area, hidden bridge only shows at the free fringe end.
  hidden.alpha_composite(Image.fromarray(arr),(bx,by));parts[ii]=cropart(nm,np.array(hidden),6)
 parts.insert(0,curl)
 return earout+[back,scalp,face,brows],parts
