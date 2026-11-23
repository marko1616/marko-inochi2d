"""Pelt and fringe touch on a curved seam. Visible paint comes from the approved original;
continue the ear ground underneath in its own coordinate field, then paint new fur over it."""
def crown_study(src):
 from scipy.interpolate import PchipInterpolator
 H,W=src.shape[:2];Y,X=np.indices((H,W),dtype=float)
 # Measured on the original; these are centres of the seam, not an offset matte of it.
 xx=[161,206,219,231,237,242,249,256,263,271,279,287,296,304,310,315,321,326,331,337,342,347,353,361,367,373,380,389,397,405,411,417,424,431,440,476]
 yy=[144,151,147,144,141,138.5,133.2,126.7,120.9,111.8,103.8,99.1,94.3,89.5,88.8,89.8,87.2,87.3,88.5,88.0,88.4,89.4,91.2,94.4,98.6,102.4,107.3,115.5,124.1,130.1,132.5,134.4,135.1,133.4,126,133]
 center=PchipInterpolator(xx,yy)(np.clip(np.arange(W),xx[0],xx[-1]))
 grad=np.gradient(center); D=(Y-center[None,:])/np.hypot(1.,grad[None,:])
 # Neutral suture: keep the source's short dark accents, intermittent rim glints,
 # and gentle shadows IN the fringe. No paint bucket under the rim.
 cap=src.copy()
 crown=np.clip(D+1.65,0,1)
 # In the middle of the crown keep the actual pair of roots that feed the curl.
 # Source alpha zero in the empty hole; ear/fill never paints the old paper.
 out=[]
 def sample(m,ux,vy):
  return cv2.remap(m,ux.astype('float32'),vy.astype('float32'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(float)
 for k,nm in enumerate(('Ear L','Ear R')):
  # Construct in canonical coordinates for either side but pick SOURCE pigment
  # separately on each side; the lighting is NOT mirrored.
  U=X if not k else 650-X
  dest=Y-center[None,:]
  hid=np.maximum(dest+2.5,0)
  travel=np.interp(U,[218,232,242,250,261,270,277,286,301,323],[.31,.37,.31,-.03,-.34,-.29,-.05,.36,.57,.69])
  # pigment on a curled surface, carried from its own side of the seam.
  # Pull a directional band of the intact surface beneath the bangs; compress the width
  # of large clumps gently as their tips come out of the shadow. No tiled clone patches.
  srcu=U-hid*travel
  sx=srcu if not k else 650-srcu
  ownline=np.interp(sx.ravel(),np.arange(W),center).reshape(H,W)
  dep=2.7+8.5*(1-np.exp(-hid/17));sy=ownline-dep
  raw=im[:H].astype('float32')
  borrowed=sample(raw,sx,sy);donor_a=sample(src[:,:,3],sx,sy)
  # Start in the original, cross into the extension over a brush-width on
  # the shadow side, not in the highlight across the front hair.
  wt=np.clip((dest+5.4)/4.25,0,1);wt=wt*wt*(3-2*wt)
  paint=raw*(1-wt[:,:,None])+borrowed*wt[:,:,None]
  alpha=src[:,:,3]*(1-wt)+donor_a*wt
  # Paint the outer lobe in semi-opaque passes: first cool its basal shadow,
  # next nominate two clumps of fur, then a few asymmetrical tapered half-tones.
  # Each brush is curved and pressure-tapered, with a soft edge across the
  # light side and a sharper return where the next clump overlaps.
  E=np.clip((dest+.8)/8,0,1);E=E*E*(3-2*E)
  def glaze(c,w):
   nonlocal paint
   b=np.clip(w,0,1)[:,:,None];paint+=b*(np.array(c)-paint)
  u=srcu
  glaze([171,105,112], E*(.10+.22*np.exp(-((u-249)/19)**2)+.12*np.exp(-((u-280)/11)**2)))
  def br(u0,dy,run,drift,curve,w,c,op,light=False):
   p=np.clip((hid-dy)/run,0,1)
   width=.08+w*np.sin(np.pi*p)**.75
   axis=u0+drift*p+curve*np.sin(np.pi*p)
   cross=(u-axis)/(width*np.where(u<axis,1.35 if light else .82,.90 if light else 1.4))
   wash=np.exp(-cross**2*1.7)*np.sin(np.pi*p)**.64*op
   glaze(c,E*wash)
  br(252,-5,27,-4,1.1,3.5,[249,200,186],.57,True)
  br(255,-4,24,-3.3,1.1,1.1,[208,137,131],.58)
  br(264,-6,31,-6.3,-.8,5,[255,224,208],.63,True)
  br(261,-2,19,-4.9,.5,1.1,[244,188,174],.73)
  br(274,-6,29,-3.8,1.0,3.9,[250,215,201],.62,True)
  br(277,-1,21,-3,-.6,1.2,[226,164,153],.53)
  br(286,-4,27,2.6,1.4,4,[250,203,190],.46,True)
  # Dry-brush / loaded-brush pair on the cuff of white fleece. Deliberately
  # draw groups, not even hatching; this is the occluded continuation of the
  # triangular scallops above. Form turns into cool pink reflected light.
  tr='translate(650 0) scale(-1 1)' if k else ''
  marks=(
   ('M253.5 132.1 Q260.5 127.6 267.2 123.2 Q265.2 129.8 259.3 135.8 Q260.4 132.2 260.3 130.8 Q256.5 132.5 253.5 132.1 Z','#e9ac9f',.62),
   ('M255.4 130.7 Q267.8 125.7 271.5 114.3 C273.1 123.1 268.9 132.3 264.2 137.3 Q265.3 133.2 264.5 130.8 Q260.8 134.1 256.2 135.3 Q258.9 132.9 259.8 130.8 Q256.8 131.4 255.4 130.7 Z','#f9d3bf',.80),
   ('M261.7 130.5 Q268.2 127.6 270.1 122.9 Q269.6 129.8 265.7 133.4 Q266.2 130.1 261.7 130.5 Z','#ffe0ce',.57),
   ('M268.5 122.8 C274.7 117.1 276.8 112.5 276 105.6 Q281.8 116.6 275.8 128.4 Q275.7 124.1 274.6 123.3 Q270.5 128 267.2 128.8 Q269.3 125.9 270.2 123.8 Z','#fbd8c5',.79),
   ('M274.9 109.2 Q275.8 118.6 270.6 124.1 Q273.8 123.2 275.6 118.9 Q276.1 123.9 274.5 128.1 Q279.7 119.8 274.9 109.2 Z','#e9b5a7',.59),
   ('M246.2 141.9 Q252.8 137.6 255.4 133.3 Q256.6 137.8 248.1 145.1 Q249.1 142.5 246.2 141.9 Z','#f4c5b3',.60),
   ('M243.3 145.5 Q249.2 144.8 251.4 142.1 Q250.1 145.8 245.6 147.4 Z','#dba398',.46),
   ('M280.4 113.3 C284.5 116.8 285.8 118.1 287.9 120.2 C284 118.8 281.6 116.7 280.4 113.3 Z','#d29188',.57))
  for shape,tone,opacity in marks:
   b=render('<g transform="'+tr+'">'+path(shape,tone)+'</g>',(0,0,W,H))
   mix=b[:,:,3:4].astype(float)/255.*opacity*E[:,:,None]
   paint+=(b[:,:,:3].astype(float)-paint)*mix
  # Original outer contour and all fine white ear tufts above the suture.
  # Euclidean clipping window separates cowlick from the inner edge; only
  # extension has new highlights or shape, neutral visible region stays intact.
  bound=np.interp(Y,[0,14,28,50,66,81,89,108,138,175],[250,253,264,281,290.5,299.5,305.8,317,337,357])
  if k:bound+=np.interp(Y,[14,89,138],[1,-.6,-.3])
  ag=np.clip(bound-U+.95,0,1)
  # Never bring the head/hair silhouettes next to the ear into this layer.
  bot=PchipInterpolator([150,220,228,232,240,251,265,281,305,323,352],[92,102,121,136,147,156,157,147,128,112,92])(np.clip(U,150,352))
  alpha*=ag*np.clip(bot-Y+.4,0,1)
  alpha*=np.where(k,X>326,X<326)
  out.append(cropart(nm,np.dstack([np.rint(np.clip(paint,0,255)),np.rint(np.clip(alpha,0,255))]).astype('uint8'),5))
 # Ahoge retained from the original instead of a flat warm plastic hook.
 # Its free tip slips behind one ear in the neutral illustration, so extend
 # a tiny tapered supported tip underneath it. Left wisp and hole stay open.
 d='M322.2 97.0 C317.9 93.6 313.6 89.9 311.8 88.9 Q308.9 88.1 307.2 88.8 C304.5 84.9 305 78.2 308.8 74.1 C315.2 64.4 325.4 64.3 334.8 69.7 Q342.6 72.3 347.6 79.9 L345.4 82.8 C339.4 74.1 333.2 73.4 329.7 74.8 C322.6 76.4 321.6 81.1 322.1 86.9 Q322.7 91.3 326.7 96.3 Z'
 amask=mask(d)
 original=src.copy();original[:,:,3]=np.minimum(src[:,:,3],amask)
 # The original separates from the bright paper in the hole with very fine
 # coverage. Avoid opaquely copying the paper on the detached side filament.
 bg=np.array([235.,229.,231.]);dd=np.max(np.abs(original[:,:,:3].astype(float)-bg),axis=2)
 original[:,:,3]=np.rint(original[:,:,3]*np.clip((dd-4)/15,0,1))
 tip=path('M340.4 76.1 Q346.4 79.5 348.5 86.2 Q345.8 82.6 342.1 79 Z','#e2a89a')+path('M341.3 76.6 Q345.3 79 347.4 83.5 Q344 79.4 342.4 79 Z','#f3c0ad')
 art=Image.fromarray(render(tip,(0,0,W,H)));art.alpha_composite(Image.fromarray(original))
 return crown,cap,out,cropart('Outer curl',np.array(art),4)
