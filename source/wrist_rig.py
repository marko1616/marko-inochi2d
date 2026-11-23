akeys=[-1,-.5]+[i/16 for i in range(17)]
rest=wrist_pose(0,0)
wrist=node(701,'L wrist pivot','Node',0)
wrist['transform']=dict(trans=[rest[0]-338,rest[1]-513,0],rot=[0,0,0],scale=[1,1]);wrist['children']=[]
p=next(p for p in pp if p['name']=='L arm')
for axis,key in enumerate(('transform.t.x','transform.t.y','transform.r.z')):
 grid=[[round(wrist_pose(a,w)[axis]-rest[axis],6) for w in (-1,0,1)] for a in akeys]
 p['bindings'].append(dict(node=701,param_name=key,values=grid,isSet=[[True]*3 for a in akeys],interpolate_mode='Linear'))
p=next(p for p in pp if p['name']=='Breath')
for k,v in zip(('transform.t.x','transform.t.y'),delta('Breath',*rest[:2],'L Cuff')):
 p['bindings'].append(dict(node=701,param_name=k,values=[[-v],[0],[v]],isSet=[[True]]*3,interpolate_mode='Linear'))
turns=[i/12 for i in range(13)];spreads=[0,.5,1]
ps=dict(uuid=130,name='L hand surface',is_vec2=True,min=[0,0],max=[1,1],defaults=[0,0],axis_points=[turns,spreads],bindings=[])
for n,pts,mesh in layers:
 if n not in gesture_hand_names:continue
 nd=next(nd for nd in root['children'] if nd['name']==n)
 root['children'].remove(nd);wrist['children'].append(nd)
 base=np.array([hand_local_delta(n,x,y,0,0) for x,y in pts])
 nd['mesh']['verts']=[round(v-wrist['transform']['trans'][i%2]+base[i//2,i%2],6) for i,v in enumerate(nd['mesh']['verts'])]
 vals=[[(np.array([hand_local_delta(n,x,y,t,sp) for x,y in pts])-base).round(4).tolist() for sp in spreads] for t in turns]
 ps['bindings'].append(dict(node=nd['uuid'],param_name='deform',values=vals,isSet=[[True]*len(spreads) for t in turns],interpolate_mode='Linear'))
assert set(n['name'] for n in wrist['children'])==gesture_hand_names and len(wrist['children'])>=5
root['children'].append(wrist);pp.append(ps)
