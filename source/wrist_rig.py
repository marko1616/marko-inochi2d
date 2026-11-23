# Each cuff/hand pair resolves from the same shoulder/elbow/forearm frame.
# Wrist pivots own their child verts. The hands never stretch with sleeve mesh.
akeys=[i/16 for i in range(-16,17)]
turns=sorted({i/12 for i in range(13)} | {REST_TURN});spreads=[0,.5,1]
for right in (False,True):
 side='R' if right else 'L';wid=701+int(right)
 rest=wrist_pose(0,0,right)
 wrist=node(wid,side+' wrist pivot','Node',0)
 wrist['transform']=dict(trans=[rest[0]-338,rest[1]-513,0],rot=[0,0,0],scale=[1,1]);wrist['children']=[]
 p=next(p for p in pp if p['name']==side+' arm')
 assert len(akeys)==len(p['axis_points'][0])
 for axis,key in enumerate(('transform.t.x','transform.t.y','transform.r.z')):
  grid=[[round(wrist_pose(a,w,right)[axis]-rest[axis],6) for w in (-1,0,1)] for a in akeys]
  p['bindings'].append(dict(node=wid,param_name=key,values=grid,isSet=[[True]*3 for a in akeys],interpolate_mode='Linear'))
 p=next(p for p in pp if p['name']=='Breath')
 for k,v in zip(('transform.t.x','transform.t.y'),delta('Breath',*rest[:2],side+' Cuff')):
  p['bindings'].append(dict(node=wid,param_name=k,values=[[-v],[0],[v]],isSet=[[True]]*3,interpolate_mode='Linear'))
 ps=dict(uuid=130+int(right),name=side+' hand surface',is_vec2=True,min=[0,0],max=[1,1],defaults=[REST_TURN,0],axis_points=[turns,spreads],bindings=[])
 names={n for n in gesture_hand_names if n.startswith(side+' ')}
 for n,pts,mesh in layers:
  if n not in names:continue
  nd=next(nd for nd in root['children'] if nd['name']==n)
  root['children'].remove(nd);wrist['children'].append(nd)
  base=np.array([hand_local_delta(n,x,y,REST_TURN,0) for x,y in pts])
  nd['mesh']['verts']=[round(v-wrist['transform']['trans'][i%2]+base[i//2,i%2],6) for i,v in enumerate(nd['mesh']['verts'])]
  vals=[[(np.array([hand_local_delta(n,x,y,t,sp) for x,y in pts])-base).round(4).tolist() for sp in spreads] for t in turns]
  ps['bindings'].append(dict(node=nd['uuid'],param_name='deform',values=vals,isSet=[[True]*len(spreads) for t in turns],interpolate_mode='Linear'))
 assert set(n['name'] for n in wrist['children'])==names and len(names)==8
 root['children'].append(wrist);pp.append(ps)
