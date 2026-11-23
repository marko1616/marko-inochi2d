# Optional additive path for a wave starting at horizontal extension.
# Axis X matches arm on [-1,1]; Y blends between ordinary lift and direct FK arc.
route=dict(uuid=158,name='L lift route',is_vec2=True,min=[-1,0],max=[1,1],defaults=[0,0],axis_points=[[(a+1)/2 for a in akeys],[0,1]],bindings=[])
def bind_route(uid,k,v):
 route['bindings'].append(dict(node=uid,param_name=k,values=v,isSet=[[True,True] for a in akeys],interpolate_mode='Linear'))
for n,pts,mesh in layers:
 if n not in ('L Sleeve','L Cuff','L Elbow pleat'):continue
 uid=next(a['uuid'] for a in root['children'] if a['name']==n)
 rows=[]
 for a in akeys:
  rows.append([[[0,0] for _ in pts],[(np.array(gesture_delta(n,x,y,10+a,0))-gesture_delta(n,x,y,a,0)).round(4).tolist() for x,y in pts]])
 bind_route(uid,'deform',rows)
for dim,k in enumerate(('transform.t.x','transform.t.y','transform.r.z')):
 def corr(a):
  return _gframe(234,10+a,False)[dim]-_gframe(234,a,False)[dim]
 bind_route(701,k,[[0,round(corr(a),6)] for a in akeys])
pp.append(route)
