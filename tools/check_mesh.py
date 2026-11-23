import sys,struct,json,numpy as np
with open(sys.argv[1],'rb') as stream:
 stream.seek(8);j=json.loads(stream.read(struct.unpack('>I',stream.read(4))[0]))
def iterparts(n):
 yield n
 for k in n.get('children',[]):yield from iterparts(k)
parts={n['uuid']:n for n in iterparts(j['nodes'])}
p=next(p for p in j['param'] if p['name']=='Head yaw');assert p['is_vec2'] and p['min']==[-1,-1] and p['max']==[1,1]
def area(v,t):
 a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]
 return (b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
def bracket(grid,v):
 i=max(0,min(len(grid)-2,np.searchsorted(grid,v)-1));return i,(v-grid[i])/(grid[i+1]-grid[i])
rows=[]
for b in p['bindings']:
 if b['param_name']!='deform': continue
 obj=parts[b['node']];mesh=obj['mesh'];verts=np.array(mesh['verts']).reshape(-1,2);tris=np.array(mesh['indices']).reshape(-1,3);d=np.array(b['values']);base=area(verts,tris);good=abs(base)>1e-6;worst=float('inf');n=0
 for u in np.linspace(0,1,17):
  for v in np.linspace(0,1,17):
   x,s=bracket(p['axis_points'][0],u);y,t=bracket(p['axis_points'][1],v)
   new=verts+(1-s)*((1-t)*d[x,y]+t*d[x,y+1])+s*((1-t)*d[x+1,y]+t*d[x+1,y+1]);r=area(new,tris)[good]/base[good];n+=int((r<=0).sum());worst=min(worst,float(r.min()))
 rows.append({'part':obj['name'],'triangles':int(good.sum()),'min_signed_area_ratio':round(worst,4),'foldovers':n})
print(json.dumps({'sample_grid':'17 x 17, yaw/pitch only; referenced to short-rest meshes','parts':rows},indent=2));assert all(r['foldovers']==0 for r in rows)
