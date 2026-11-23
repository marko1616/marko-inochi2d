// Selected acting keys only. No discarded takes or alternative rhythms are shipped.
const chosenActs=[{"id":26,"label":"怀疑 · 藏了礼物？","ctx":"question","layout":[[-0.1,0.03,0.07,0.02],[-0.34,0.07,-0.22,0.015],[0.15,0.15,-0.62,0.14],[0.85,-0.39,-0.85,0.23],[0.66,-0.27,-0.72,0.15],[0.65,-0.31,-0.61,0.16],[0.74,-0.28,-0.73,0.13],[0.64,-0.25,-0.76,0.15]],"timing":[95,240,490,860,295,705,900],"lead":[-32,18,-55,25]},{"id":27,"label":"认出你了","ctx":"smile","layout":[[-0.26,0.1,-0.7,0.015],[-0.22,-0.09,-0.85,0.02],[-0.16,0.17,0.06,0.12],[0.47,0.35,0.27,0.94],[0.4,0.2,0.15,0.68],[0.46,0.19,0.2,0.76],[0.35,0.16,0.12,0.62],[0.43,0.23,0.1,0.7]],"timing":[110,272,535,790,240,660,885],"lead":[-18,-5,-86,73]},{"id":28,"label":"想反驳，又改口","ctx":"question","layout":[[-0.33,-0.07,0.02,0.045],[-0.62,-0.19,0.54,0.11],[-0.31,-0.29,0.51,0.36],[-0.32,0.54,0.65,0.41],[-0.35,0.42,0.59,0.24],[-0.38,0.47,0.6,0.28],[-0.33,0.38,0.56,0.21],[-0.31,0.44,0.58,0.26]],"timing":[80,235,570,800,175,515,910],"lead":[20,10,-50,-42]},{"id":29,"label":"听到夸奖","ctx":"smile","layout":[[-0.19,0.02,0.29,0.02],[-0.29,-0.12,0.1,0.025],[-0.14,0.03,-0.59,0.08],[0.3,-0.33,-0.87,0.64],[0.18,-0.25,-0.7,0.43],[0.21,-0.27,-0.77,0.52],[0.15,-0.24,-0.71,0.38],[0.19,-0.22,-0.65,0.47]],"timing":[220,505,955,1360,330,685,1040],"lead":[-15,35,-110,108]},{"id":30,"label":"卖个关子 · 定格","ctx":"question","still":[-0.36,0.64,-0.65,0.31]}];
function gestureSpline(x,y){
 let n=x.length,h=[],delta=[],s=y.map(()=>0);
 for(let i=0;i<n-1;i++){h[i]=x[i+1]-x[i];if(h[i]<=0)throw Error('knot order');delta[i]=(y[i+1]-y[i])/h[i]}
 for(let i=1;i<n-1;i++)if(delta[i]*delta[i-1]>0){const a=2*h[i]+h[i-1],b=h[i]+2*h[i-1];s[i]=(a+b)/(a/delta[i-1]+b/delta[i])}
 // Place the stationary tangent at a real extremum or the exact loop seam.
 return t=>{if(t<=x[0])return y[0];if(t>=x[n-1])return y[n-1];let i=0;while(t>x[i+1])i++;let u=(t-x[i])/h[i];return (1+2*u)*(1-u)**2*y[i]+u*(1-u)**2*h[i]*s[i]+u*u*(3-2*u)*y[i+1]+u*u*(u-1)*h[i]*s[i+1]};
}
function compileAct(rec){
 if(rec.still)return ()=>rec.still;
 const c=rec.timing,rows=rec.layout,curves=rec.lead.map((lag,j)=>{
  const entry=gestureSpline([0,c[0]+.35*lag,c[1]+lag,c[2]+lag,c[3]+lag,2000],[0,0,1,2,3,4].map(i=>rows[i][j]));
  const tail=gestureSpline([2000,2000+c[4]+.38*lag,2000+c[5]+.45*lag,2000+c[6]+.30*lag,3200],[4,5,6,7,4].map(i=>rows[i][j]));
  return ms=>ms<=2000?entry(ms):tail(ms)
 });return ms=>curves.map(f=>f(ms))
}
const acts13=new Map(chosenActs.map(rec=>[rec.id,{...rec,read:compileAct(rec)}]));
// These are the native camera-independent face parameters used to draw the two
// registered portraits, not a flat screen-space face or a baked video.
const contexts13={smile:{tilt:-.12,lid:.10,lookY:-.12,yaw:.12,pitch:.05,mouth:1},
 question:{tilt:.22,lid:.38,lookY:.12,yaw:-.14,pitch:.13,mouth:-1}};
const exprState=[0,0,0,0],exprSliders=[],exprAxes=['左眉高低','右眉高低','嘴巴开合','嘴形 · 圆口／笑口'];
let drawExpr=exprState.slice(),activeAct=null,releaseAct=null;
const ep=document.createElement('fieldset'),eg=document.createElement('legend');
eg.textContent='表情 · 四段表演与一张定格';ep.append(eg);controls.prepend(ep);
const status13=document.createElement('div');status13.id='take-status';status13.setAttribute('role','status');
const stop13=document.createElement('button');stop13.id='end-take';stop13.textContent='结束 · 回到手调';
const neutral13=document.createElement('button');neutral13.textContent='平静';neutral13.dataset.expr='平静';
const actButtons=new Map();
const exprChannels=[0,4,15,16,20,21];
function snapshotFace(){return {e:drawExpr.slice(),p:exprChannels.map(i=>vals[i])}}
function updateActUI(){
 const id=activeAct?.rec.id;for(const [n,b] of actButtons)b.setAttribute('aria-pressed',String(n===id));
 const a=activeAct?.rec;status13.textContent=a?(a.still?'静态布局 · 不播放节奏':'表演中 · 结尾小循环')+'：'+a.label:'手动表情';
 stop13.disabled=!a;neutral13.setAttribute('aria-pressed',String(!a&&exprState.every(x=>x===0)));
}
function startAct(id){
 const rec=acts13.get(id);activeAct={rec,at:performance.now(),from:rec.still?null:snapshotFace()};releaseAct=null;updateActUI()
}
for(const rec of chosenActs){let b=document.createElement('button');b.textContent=rec.label;b.dataset.take=''+rec.id;b.dataset.mode=rec.still?'static':'motion';b.onclick=()=>startAct(rec.id);actButtons.set(rec.id,b);ep.append(b)}
function endAct(soft=false){
 if(soft&&activeAct){releaseAct={at:performance.now(),from:snapshotFace()}}else releaseAct=null;
 activeAct=null;updateActUI()
}
stop13.onclick=()=>endAct(true);ep.append(stop13,status13,neutral13);
function setExpression(v){for(let j=0;j<4;j++){exprState[j]=v[j];exprSliders[j].value=v[j]}updateActUI()}
exprAxes.forEach((n,j)=>{let l=document.createElement('label'),e=document.createElement('input');l.textContent=n;e.id='param'+(26+j);e.type='range';e.min=j===2?0:-1;e.max=1;e.step=.01;l.append(e);ep.append(l);exprSliders.push(e);e.oninput=()=>{let v=exprState.slice();v[j]=+e.value;setExpression(v)}});
neutral13.onclick=()=>{endAct();setExpression([0,0,0,0])};
const recall=document.createElement('button'),storeFace=document.createElement('button');let custom=null;const key='peach13.expression.slot1';
try{let obj=JSON.parse(localStorage.getItem(key));if(Array.isArray(obj)&&obj.length===4&&obj.every((x,j)=>Number.isFinite(x)&&x<=1&&x>=(j===2?0:-1)))custom=obj}catch(e){}
recall.disabled=!custom;recall.textContent='调用我的表情';recall.onclick=()=>{if(custom){endAct();setExpression(custom)}};
storeFace.textContent='记住手动眉嘴';storeFace.onclick=()=>{custom=exprState.slice();recall.disabled=false;try{localStorage.setItem(key,JSON.stringify(custom));storeFace.title='已保存到当前浏览器'}catch(e){storeFace.title='当前页面内可调用，关闭后不保留'}};
ep.append(storeFace,recall);
document.getElementById('reset').addEventListener('click',neutral13.onclick);
document.addEventListener('input',e=>{const m=/^param(\d+)$/.exec(e.target.id);if(m&&([...exprChannels,26,27,28,29].includes(+m[1])))endAct()},true);
setExpression([0,0,0,0]);
function blendFace(prior,k){for(let j=0;j<4;j++)drawExpr[j]=mix(prior.e[j],drawExpr[j],k);
 exprChannels.forEach((i,j)=>{vals[i]=mix(prior.p[j],vals[i],k)})}
function performFace(now){
 drawExpr=exprState.slice();const a=activeAct;if(!a){if(releaseAct){const elapsed=now-releaseAct.at;
  if(elapsed<160)blendFace(releaseAct.from,smooth(0,160,elapsed));else releaseAct=null}return}
 const dt=Math.max(0,now-a.at),rec=a.rec,ctx=contexts13[rec.ctx];
 const t=rec.still?2000:dt<=3200?dt:2000+(dt-3200)%1200;
 const [L,R,G,M]=rec.read(t);drawExpr=[L,R,M,ctx.mouth];
 // Respect head/idle/wave input instead of replacing the full head pose;
 // with controls at neutral these recover the exact portrait context angles.
 const bound=x=>Math.max(-1,Math.min(1,x));
 vals[0]=bound(vals[0]+ctx.tilt);vals[4]=Math.max(vals[4],ctx.lid);
 vals[15]=G;vals[16]=ctx.lookY;vals[20]=bound(vals[20]+ctx.yaw);vals[21]=bound(vals[21]+ctx.pitch);
 if(a.from&&dt<140)blendFace(a.from,smooth(0,140,dt))
}
