# Hand-drawn torso inset in original 573px art coordinates. The order matters:
# skin < T-shirt including its hidden corners < the two zip facings.
def paint_collar():
 box=(0,0,573,315)
 defs='''<defs>
 <linearGradient id="skin" x1="0" y1="0" x2=".13" y2="1"><stop stop-color="#bb807c"/><stop offset=".47" stop-color="#e8ae9e"/><stop offset=".82" stop-color="#ffdac7"/><stop offset="1" stop-color="#ffe2d3"/></linearGradient>
 <linearGradient id="jersey" x1="0" x2="1" y2=".2"><stop stop-color="#d0aaa0"/><stop offset=".13" stop-color="#ebcfc6"/><stop offset=".37" stop-color="#ffe6d8"/><stop offset=".69" stop-color="#f7ded2"/><stop offset=".88" stop-color="#e9c7b8"/><stop offset="1" stop-color="#c19c97"/></linearGradient>
 <linearGradient id="rib" x1="0" x2=".96" y2=".2"><stop stop-color="#bea098"/><stop offset=".18" stop-color="#ead3c8"/><stop offset=".4" stop-color="#ffeadc"/><stop offset=".65" stop-color="#fae5d9"/><stop offset="1" stop-color="#ccb0a5"/></linearGradient>
 <linearGradient id="top" x1="0" x2=".96" y2=".7"><stop stop-color="#655660"/><stop offset=".25" stop-color="#3b3847"/><stop offset=".69" stop-color="#424050"/><stop offset="1" stop-color="#302e3e"/></linearGradient>
 <linearGradient id="tape" x2=".9" y2=".1"><stop stop-color="#a48684"/><stop offset=".32" stop-color="#e5c5b1"/><stop offset=".64" stop-color="#f2d7c1"/><stop offset="1" stop-color="#a38b88"/></linearGradient>
 </defs>'''
 art=defs
 art+=path('M309 250 Q323 255 341 250 L342.4 271 Q343 275.6 350.8 278 L371 283 Q371 301 359 306 L291 306 Q284 301 278 286 L298.5 278.9 Q307.6 276.8 308.5 271.6 Z','url(#skin)')
 # Subdued collarbone reflected warm light, lost edges towards middle.
 art+=path('M292 283.2 Q300.6 280.4 311 283 C314 283.8 317 286 318.5 286.9 Q312.4 284.6 307 284.2 Q298 283.1 292 284.5 Z','#eeb8a9')
 art+=path('M336 285.7 Q340 280.8 348.6 281.9 Q354 282.4 360 281.9 Q355.5 284.2 349.8 283.7 Q341.3 282.7 336 285.7 Z','#efbcad')
 # Both ends of the knit extend several pixels beneath the foreground facing;
 # neither terminates against paper/skin like the isolated U in v6.
 art+=path('M277.2 280.6 Q281.4 280.5 287.8 284.2 C297.8 290.1 313.6 295.1 326.9 295.9 C340.4 296.2 353.4 290.7 365.4 283.9 Q371 280.1 376 278.6 L382 314 H275 Z','url(#jersey)')
 art+=path('M277.2 280.6 Q283 280.4 288 284 C298.8 290.1 314 294.9 326.9 295.6 C339.8 296.3 354.5 290 365.4 283.6 Q371.4 279.4 376 278.6 L375 284.1 Q358.3 293.2 347.3 297.2 C340 300 332.3 301.2 326.4 301.1 C308 299.9 292.9 293.2 277.3 286.4 Z','url(#rib)')
 art+=path('M278.3 280.5 Q283.9 281.4 288 284 C302.8 292.3 316.6 295.7 327.1 295.8 C341.8 296.1 355.5 289.7 365.7 283.7 L375.2 278.8','none','#9b7974',.96)
 art+=path('M290.8 287.4 Q312.2 298.4 327.1 298.2 Q338.4 298.4 350.3 293.8','none','#f9e7d9',.57)
 art+=path('M282.6 289.2 Q309.6 302.6 326.4 301.4 Q343.4 302.1 364.3 290.4','none','#d9bdb2',.57)
 # Facing returns: top folded edge and narrow cast-shadow against the jersey.
 # Paint the hidden roll first. The surviving stud and diagonal binding are
 # conserved source, not guessed hardware. Facings run out well below the inset.
 art+=path('M267.4 283.9 Q275.4 284.2 289.6 285.3 L295.1 315 H274 Z','#bd9a92')
 art+=path('M266.6 281.8 Q274.6 280.5 288.7 283.4 L292.2 315 H270 Z','url(#top)')
 art+=path('M267 283 Q276 282.3 288.3 284 L288.6 285.8 Q277.2 284.1 268.2 284.6 Z','#65535a')
 art+=path('M288.7 283.5 Q289.8 292.1 292.3 314 L291 314 Q288.2 296.4 287.4 284.1 Z','url(#tape)')
 art+=path('M365.2 284.5 Q367.4 282.1 371.5 281.2 L379.7 278 L384.8 306.3 L362.5 312.5 Q364 305.9 365.8 301.5 Q367.6 293.9 365.2 284.5 Z','url(#top)')
 art+=path('M365.2 284.5 Q367.6 282.2 374.5 280.5 Q371.2 282.9 366.7 285.8 Q368.6 296.9 364.8 304.9 Q367.3 295.4 365.2 284.5 Z','#796567')
 arr=render(art,box)
 # Merge into the surviving source folds below the repair, retaining originals.
 yy,xx=np.indices(arr.shape[:2]);arr[:,:,3]=np.rint(arr[:,:,3]*np.clip((312-yy)/8,0,1)*np.clip((yy-251)/13,0,1))
 out=Image.fromarray(body);out.alpha_composite(Image.fromarray(arr));body[:]=np.array(out)
 # In front: conserve the original snap, folded lip and zip tape. Tight
 # hand-traced mattes do not borrow neighboring hair or neckline pixels.
 draw='M269.5 285.7 Q278 285.9 288.1 288.2 L292.7 318.6 L274.9 318.6 Z'
 right='M380.5 282 L397 277 L407 306 L366 321 L355 312.8 L379.3 305.8 Z'
 alpha=render(path(draw,'white')+path(right,'white'),box)[:,:,3]
 orig=np.dstack([im[:315],alpha]); layer=Image.fromarray(orig)
 final=Image.fromarray(body);final.alpha_composite(layer);body[:]=np.array(final)
