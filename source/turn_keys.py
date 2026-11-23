# Oriented pose drawings in source image coordinates; calibrate to Aka's half-yaw key,
# not its full +/- end. Invert by reflecting the geometry AND the key, not by
# negating the same displacement (doing so cannot swap near/far widths).
def interp(v,points):
 return float(np.interp(v,[p[0] for p in points],[p[1] for p in points]))
def turn_key(x,y,n,s):
 sign=1 if s>=0 else -1;t=abs(s);u=sign*(x-326)
 if not t:return (0,0)
 eye=n.startswith('Eye ');face=n in ('Scalp','Face paint','Brows and closed lids')
 hair=n.startswith(('Fringe','Cheek','Outer'))
 lock=' lock ' in n or 'nape bridge' in n
 if not (eye or face or hair or lock or n=='Rear bob'):return (0,0)
 # Near eye 0.98w, far eye 0.80w, centers +0.121 / +0.063 facial widths.
 if eye:
  cx=296 if n.startswith('Eye L') else 358;far=sign*(cx-326)>0
  dx=(8.8 if far else 16.7)-(u-sign*(cx-326))*(.20 if far else .022)
  dy=(.4 if far else -.35)+(y-207)*(-.025 if far else .0)
 elif face:
  dx=interp(u,[(-115,5),(-75,11.8),(-56,17.1),(-42,16.95),(-20,16.5),(-6,19.7),(0,20.4),(14,13.1),(23,10.6),(43,6.6),(59,4.4),(76,3.2),(115,1.2)])
  # Narrow chin and near cheek travel less than the nose.
  dz=interp(y,[(82,.36),(120,.70),(179,1),(224,1),(240,.87),(263,.52),(290,.46)])
  dx*=dz;dy=.48*max(-1,min(1,u/38))
 elif hair:
  # A continuous projected cap: all adjacent strand boundaries evaluate the same field.
  # The choppy tips sit forward, outer silhouette recedes to the rear shell.
  dx=interp(u,[(-155,-5),(-120,-4),(-105,-2),(-80,7),(-55,14.5),(-30,18.4),(0,21.1),(24,19.5),(49,14.2),(75,6.7),(100,-1.4),(140,-5)])
  depth=interp(y,[(10,.18),(67,.36),(98,.48),(132,.71),(179,.97),(208,1),(249,.93),(286,.86)])
  dx=dx*depth-1.1*(1-depth);dy=.4*max(-1,min(1,u/68))
 elif lock:
  ua=sign*((243 if n.startswith('L') else 406)-326)
  dx=interp(ua,[(-100,2),(-83,6.2),(80,4.3),(100,1)])*interp(y,[(220,1),(280,1),(396,.72),(555,.62)])
  dy=0
 elif n=='Rear bob':dx=-3.5-.018*u;dy=0
 else:
  dx=-7.7-.017*u;dy=-.3
 return (round(sign*t*dx,4),round(t*dy,4))

def ear_project(side,x,y,axis,key):
 # Plane of an outward-facing pinna, based at the skull socket. Lift the
 # material plane to 3-D once, rotate rigidly, then project. All material
 # points share the same orthographic basis; there are no facial skin weights.
 bx,by=(264,119) if side=='Ear L' else (391,119)
 u,v=x-bx,y-by
 z=(.30 if side=='Ear L' else -.30)*u-.20*v
 if axis=='Head yaw':
  a=math.radians(21)*key
  return [round((math.cos(a)-1)*u+math.sin(a)*z,5),0.]
 a=math.radians(12)*key
 return [0.,round((math.cos(a)-1)*v+math.sin(a)*z,5)]

# Peach 12: the short lower face is the *rest drawing*, not a pitch extremum.
# Positive pitch looks downward. Rotation around x is applied after yaw; both
# controls index one 2D key surface, including compound-pose corrections.
def facial_surface(n):
 return (n in ('Scalp','Face paint','Brows and closed lids','Rear bob') or
         n.startswith(('Eye ','Ear ','Fringe','Cheek','Outer')) or
         ' lock ' in n or 'nape bridge' in n)

def short_rest(x,y,n):
 if not facial_surface(n) or n.startswith('Ear '):return 0.
 # Soften spatially toward the bob/outer hair, rather than moving the mask
 # below a static jaw. Keep neck, ears, and all pixels above brow unchanged.
 a=min(1.,max(0.,(y-163.)/40.))
 b=min(1.,max(0.,(y-204.)/61.))
 a=a*a*(3-2*a)
 weight=math.exp(-((x-326.)/89.)**4)
 if ' lock ' in n or 'nape bridge' in n:weight*=clip((312.-y)/35.)
 # Very small lip shelf: slide the lower-lip drawing with its local bit
 # of cheek, not by translating the mouth sprite independently.
 lip=1.15*math.exp(-((y-240.5)/10.)**2-((x-327.)/33.)**2)
 return (2.8*a-7.9*b)*weight+lip

def skull_key(x,y,n,h,v):
 # A rotation envelope: corner keys should not equal the sum of two
 # full single-axis poses. At pure yaw keep the approved eye widths.
 h=h*(1-.16*v*v);v=v*(1-.12*h*h)
 yaw,pitch=math.radians(15.)*h,math.radians(8.)*v
 cp,sp=math.cos(pitch),math.sin(pitch)
 cy,sy=math.cos(yaw),math.sin(yaw)
 ear=n.startswith('Ear ')
 lock=' lock ' in n or 'nape bridge' in n
 def plane_z(px,py):
  # Shallow lower facial plane: NEVER use the jaw as a fixed anchor while
  # sliding the eye sockets up/down (11B). Nose has a small extra relief.
  profile=interp(py,[(58,-10),(85,0),(110,12),(161,36),(183,40),
                     (202,41),(220,42),(232,40),(246,37),(265,33),(289,28)])
  lateral=math.exp(-((px-326.)/105.)**2)
  return profile*(.32+.68*lateral)
 if ear:
  bx,by=(264,119) if n=='Ear L' else (391,119)
  dx,dy=turn_key(bx,by,'Outer L' if n=='Ear L' else 'Outer R',h)
  # Rigid local pinna, projected as a plane set in the same moving skull.
  u,w=x-bx,y-by;z=(.30 if n=='Ear L' else -.30)*u-.20*w
  a=math.radians(21.)*h;C,S=math.cos(a),math.sin(a)
  dx+=(C-1)*u+S*z
  dy+=(cp-1)*(by-185.)+sp*(plane_z(bx,by)*cy-(bx-326.)*sy)
  dy+=(cp-1)*w+sp*(C*z-S*u)
 else:
  dx,dy=turn_key(x,y,n,h)
  if lock:
   rootwt=clip((395.-y)/120.)
   dz=(8.*cy-(x-326.)*sy)*sp
   dy+=rootwt*((cp-1)*(y-185.)+dz)
  else:
   z=plane_z(x,y)
   if n=='Rear bob':
    # The nape curls forward below the cheek. Using one rear-plane depth
    # all the way to the bottom exposed it like a second dark jaw on upturns.
    t=clip((y-206.)/49.)*math.exp(-((x-326.)/72.)**4)
    z=9.+t*(z-9.)
   # Center of rotation is behind the face. The near and far cheek differ
   # in depth after yaw, not by shearing their screen triangles independently.
   dy+=(cp-1)*(y+short_rest(x,y,n)-185.)+sp*(z*cy-(x-326.)*sy)
 return [round(dx,4),round(dy,4)]
