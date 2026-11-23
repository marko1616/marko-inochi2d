"""Peach 09. Anatomically mirrored gloves in their own wrist-local coordinates.
One palm barrel and one owner for each digit. Roll and finger abduction are
independent shape coordinates, neither selected from discrete-opacity drawings.
Projection: local u is transverse, s distal. A finite barrel remains visible in
profile while the thumb is naturally occluded by its outline. Not a full 3D rig.
"""
_digits=('pinky','ring','middle','index','thumb')
gesture_hand_names={side+' mitten '+s for side in ('L','R') for s in (*_digits,'body','back leather','palm pads')}
# x at root, s at root, transverse tip deviation, distal length, root/tip width.
_finger={'pinky':(-11.2,254.2, 1.1,29.7,7.25,5.65),
         'ring': (-4.0,255.1,  1.7,35.7,8.8,6.4),
         'middle':(3.6,255.0, 3.3,38.6,9.5,6.7),
         'index':(11.0,253.4, 5.6,35.0,9.15,6.35),
         'thumb':(10.7,240.4,15.0,25.6,10.6,7.05)}
def _hs(t):
 t=min(1.,max(0.,t));return t*t*(3.-2.*t)
# Oblique resting glove, neither a flat dorsal view nor a paper-thin profile.
# Native rest key and linked browser motion share this model-owned value.
REST_TURN=.32
def wrist_pose(arm,wrist,right=False):
 xp,yp,t=_gframe(234.,arm,right)
 # Small ulnar/radial deviation only. No automatic outward flick on lift.
 # At T the palm lies in the forearm plane; the tiny distal curl is authored
 # on the digits, NOT a kink between cuff and hand.
 ang=t+wrist*(.095+.035*max(0.,arm))
 if arm>0 and not right:
  ang+=.098*_hs((arm-.48)/.52)
 return (649.-xp,yp,-ang) if right else (xp,yp,ang)
def _digit_curve(k,s):
 u0,s0,du,ln,_,_=_finger[k];h=max(0.,min(1.,(s-s0)/ln))
 # Fingers curve outward initially, then straighten through the last phalanx.
 if k=='thumb': return u0+du*h*(1.22-.22*h)
 return u0+du*h*(.73+.27*h)
def _digit_outline(k):
 u0,s0,du,L,w0,w1=_finger[k]
 a,b=w0/2,w1/2
 y=s0+L;f=lambda h:_digit_curve(k,s0+h*L)
 # Profile of knuckle, finger cot and curved fingertip rather than capsules.
 D=(f'M{u0-a:.3f} {s0:.3f} Q{u0:.3f} {s0-3.1:.3f} {u0+a:.3f} {s0:.3f} '
 f'C{f(.16)+a+.24:.3f} {s0+.16*L:.3f} {f(.39)+a-.32:.3f} {s0+.38*L:.3f} {f(.50)+a-.48:.3f} {s0+.50*L:.3f} '
 f'Q{f(.60)+a-.1:.3f} {s0+.56*L:.3f} {f(.72)+b+.27:.3f} {s0+.72*L:.3f} '
 f'L{f(.93)+b:.3f} {y-2.6:.3f} Q{f(1)+b-.03:.3f} {y+.58:.3f} {f(1)+.36:.3f} {y+.82:.3f} '
 f'Q{f(1)-b+.38:.3f} {y+1.04:.3f} {f(.94)-b:.3f} {y-2.24:.3f} '
 f'L{f(.70)-b-.15:.3f} {s0+.70*L:.3f} Q{f(.6)-a+.4:.3f} {s0+.62*L:.3f} {f(.50)-a+.34:.3f} {s0+.50*L:.3f} '
 f'C{f(.36)-a:.3f} {s0+.38*L:.3f} {u0-a-.42:.3f} {s0+.18*L:.3f} {u0-a:.3f} {s0:.3f} Z')
 grad={'index':'#47414d','middle':'#48424e','ring':'#423e49','pinky':'#3f3b45','thumb':'#49424e'}[k]
 g=f'<defs><linearGradient id="leather" x1="0" y1="0" x2=".94" y2=".09"><stop stop-color="#37333e"/><stop offset=".30" stop-color="{grad}"/><stop offset=".67" stop-color="#504854"/><stop offset="1" stop-color="#413b47"/></linearGradient></defs>'
 art=g+path(D,'url(#leather)','#39343e',.78)
 # Local highlights stop before entering the next knuckle or neighboring finger.
 art+=path(f'M{f(.30)+a*.48:.3f} {s0+.28*L:.2f} Q{f(.40)+a*.6:.3f} {s0+.40*L:.3f} {f(.45)+a*.49:.3f} {s0+.47*L:.2f}','none','#5a515e',.53)
 art+=path(f'M{f(.56)-a*.58:.2f} {s0+.53*L:.2f} Q{f(.56):.2f} {s0+.57*L:.2f} {f(.56)+a*.34:.2f} {s0+.55*L:.2f}','none','#3e3945',.60)
 return art
def _hand_parts(right=False):
 side='R' if right else 'L'
 # Order far to near: no moment with duplicated fingers or floating thumb. The
 # thumb image occupies ONE layer through the whole turn, crosses behind palm.
 out=[]
 for d in (*_digits,):
  out.append(_gsprite(side+' mitten '+d,_digit_outline(d),right,4))
 # The unbroken cuff sits in front of the whole palm; return skin extends inside
 # cuff. The distal silhouette is softly scalloped at the knuckles.
 outline='M-10.8 225.3 Q-3 222.5 9.7 225.3 Q10 232.4 13.6 239.7 Q16.6 245.4 16.6 252.1 L15.8 258.2 Q14.7 262.0 10.7 262.1 Q7.7 262.1 6.8 260.2 Q4.6 263.4 2.1 263.4 Q-.3 263.5 -1.2 261.4 Q-3.2 263.1 -6.4 262.1 Q-8.4 261.9 -9.4 260.5 Q-10.5 261.6 -12.8 260.3 Q-15.3 258.3 -15.0 253.1 L-14.2 245.4 Q-13.9 239.6 -12.1 234.6 Z'
 out.append(_gsprite(side+' mitten body',path(outline,'url(#gg)')+
  path('M-10.8 225.3 Q-11.3 230.3 -12.1 234.6 Q-14.6 242.7 -15 253.3 Q-15.4 257.8 -13.8 259.4 M9.7 225.3 Q10.2 232.5 13.6 239.7 Q17.1 246 16.5 252.6 L15.9 257.8','none','#3c3541',.72),right,4))
 # Surface marks recede into (and are concealed by) the tangent plane before
 # the opposite face becomes visible; no opacity swap of the silhouette.
 leather='<defs><linearGradient id="hide" x1=".12" y1="0" x2=".75" y2="1"><stop stop-color="#514956"/><stop offset=".52" stop-color="#4a4451"/><stop offset="1" stop-color="#46414d"/></linearGradient><linearGradient id="pad" x1="1" y1=".18" x2=".14" y2=".85"><stop stop-color="#5f535f"/><stop offset=".48" stop-color="#554b58"/><stop offset="1" stop-color="#49424f"/></linearGradient></defs>'
 back=leather+path('M-9.5 238.4 Q-3.8 235.5 3.0 235.8 Q7.3 235.8 10.5 238.3 Q13.4 244.7 12.1 251.7 Q6.8 251.7 2.9 252.4 Q-2.1 252.9 -7.2 255.1 Q-6.1 246.4 -9.5 238.4 Z','url(#hide)')
 back+=path('M-8.6 238.9 Q.6 235 9.9 238.6 M-6.1 253.5 Q2.4 249.3 9.8 250.4','none','#5d5361',.65)
 back+=path('M-4.1 240.0 Q-2.1 244.6 -2.0 248.2 M1.0 239 Q3 243.4 3.3 247.0 M5.3 238.7 Q7.8 241.8 8.3 245.2','none','#463f4c',.62)
 out.append(_gsprite(side+' mitten back leather',back,right,4))
 palm=leather+path('M11.7 239.6 Q7.1 236.8 3.2 241.9 Q.7 245.4 2.8 249.5 Q5.5 253.2 10.9 254.4 Q8.1 249.6 9.2 245.6 Q11.1 243.8 11.7 239.6 Z','url(#pad)')
 palm+=path('M-11.4 244.3 Q-13 250.2 -11.5 254.7 Q-10.2 256.3 -8.8 255.7 Q-11.2 252.1 -10.3 247.9 Z','#4d4652')
 palm+=path('M-9.3 257.1 Q-3.7 252.4 3.2 255.2 M5.1 250.1 Q6.7 246.2 10.4 245.1 M-3.6 259 Q.2 257.8 3.6 257.9','none','#655965',.75)
 out.append(_gsprite(side+' mitten palm pads','<g transform="scale(-1 1)">'+palm+'</g>',right,4))
 return out
def _left_hand_parts():return _hand_parts(False)
def _right_hand_parts():return _hand_parts(True)
def _hand_us(n,u,s,turn,spread):
 # Rotate the transverse/depth cross-section around a longitudinal palm axis.
 # Cosine gives width continuously; nonzero thickness prevents profile collapse.
 c=math.cos(math.pi*turn);v=math.sin(math.pi*turn)
 k=n[9:] # L mitten + space
 if k in _finger:
  u0,s0,du,L,_,_=_finger[k];h=max(0.,min(1.,(s-s0)/L));axis=_digit_curve(k,s)
  extend={'thumb':1.9,'index':2.5,'middle':-.5,'ring':-.4,'pinky':-3.2}[k]
  fan={'thumb':4.4,'index':3.3,'middle':-2.8,'ring':-7.4,'pinky':-11.5}[k]
  x=axis+fan*spread*h
  # Fingers overlap in the side projection. Trace the same landmark through
  # half turn; thumb goes farther into the far/occluded side than the fingers.
  # In profile the palm is horizontal, not vertical. The fingers relax at
  # their second joints towards the floor, more for ring/pinky than index;
  # the foreshortened thumb reads as a separate pad below the near edge.
  dep={'thumb':2.7,'index':-1.3,'middle':.8,'ring':2.2,'pinky':2.8}[k]*(.38+.62*h)
  relax={'thumb':4.8,'index':1.9,'middle':5.8,'ring':9.0,'pinky':12.0}[k]
  dep+=relax*(.16*h+.84*h*h)*(1.-.42*spread)
  xn=x*c+v*dep+(u-axis)*(1.-(.16 if k=='thumb' else .10)*v*v)
  sn=s+extend*spread*h+v*v*h*({'thumb':-6.7,'index':-1.2,'middle':-2.2,'ring':-3.2,'pinky':-4.4}[k])
  # In the relaxed three-quarter view the far knuckles sit behind the near
  # ones. Let the last two phalanges curl progressively instead of projecting
  # four extended fingers onto one ray. Fade before the existing T keys.
  pocket=_hs(turn/REST_TURN) * _hs((5/12-turn)/(5/12-REST_TURN)) * (1-spread)
  bend=h*h*pocket
  xn+=bend*{'thumb':-1.8,'index':1.4,'middle':-.8,'ring':-4.2,'pinky':-7.4}[k]
  sn-=bend*{'thumb':1.0,'index':1.5,'middle':2.4,'ring':5.2,'pinky':7.4}[k]
 else:
  if k=='body':
   xn=u*math.sqrt(c*c+.125*v*v);sn=s-.9*v*v*_hs((s-237)/27.)
  else:
   # Painted palm/dorsal patches never own silhouette. Shrink to a hidden line
   # only on approach to profile instead of reversing triangles.
   fore=max(0.,c) if k=='back leather' else max(0.,-c)
   # The source patch is authored in the hand's neutral u/s atlas. For the
   # palm surface, mirror small *design marks* into final anatomical position
   # by authoring that orientation on the source, never inverting mesh winding.
   xn=u*fore+.75*v
   sn=249+(s-249)*min(1.,fore*4)
 return xn,sn
def hand_local_delta(n,x,y,turn,spread):
 if n not in gesture_hand_names:return (0.,0.)
 right=n.startswith('R ');dx=(649.-x if right else x)-248;dy=y-336;s=-dx*_gs+dy*_gc;u=dx*_gc+dy*_gs
 un,sn=_hand_us(n,u,s,turn,spread);du=un-u;ds=sn-s
 return (round((-1 if right else 1)*(_gc*du-_gs*ds),5),round(_gs*du+_gc*ds,5))
