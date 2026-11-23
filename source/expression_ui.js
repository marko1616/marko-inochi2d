// Expression intent is separate from transient gesture/idle values. Presets
// only change these four axes; replacing a preset never resets blink or gaze.
const exprState=[0,0,0,0];
const exprAxes=['左眉高低','右眉高低','嘴巴开合','嘴角弧度'];
const faces=[
 ['平静',[0,0,0,0]], ['微笑',[.20,.16,.08,.9]],
 ['惊讶',[.96,.97,.95,.05]], ['担心',[.55,.64,.17,-.92]],
 ['生气',[-.92,-.96,.30,-.7]], ['疑惑',[.9,-.52,.10,-.22]],
 ['大笑',[.35,.42,.82,1]]
];
const ep=document.createElement('fieldset'),eg=document.createElement('legend');
eg.textContent='自定义表情 · 左右以画面为准'; ep.append(eg);
const exprBtns=[],exprSliders=[];
function setExpression(v){
 for(let j=0;j<4;j++){exprState[j]=v[j];exprSliders[j].value=v[j]}
 for(const [b,a] of exprBtns)b.setAttribute('aria-pressed',a.every((x,i)=>x===exprState[i]));
}
for(const [label,a] of faces){let b=document.createElement('button');b.textContent=label;b.dataset.expr=label;b.onclick=()=>setExpression(a);exprBtns.push([b,a]);ep.append(b)}
exprAxes.forEach((n,j)=>{const l=document.createElement('label'),e=document.createElement('input');e.id='param'+(26+j);e.type='range';e.min=j===2?0:-1;e.max=1;e.step=.01;
 l.textContent=n;l.append(e);ep.append(l);exprSliders.push(e);e.oninput=()=>{let a=exprState.slice();a[j]=+e.value;setExpression(a)}})
const recall=document.createElement('button'),storeFace=document.createElement('button');let custom=null;const key='peach11.expression.slot1';
try{let obj=JSON.parse(localStorage.getItem(key));if(Array.isArray(obj)&&obj.length===4&&obj.every((x,j)=>Number.isFinite(x)&&x<=(1)&&x>=(j===2?0:-1)))custom=obj}catch(e){}
recall.disabled=!custom;recall.textContent='调用我的表情';recall.onclick=()=>{if(custom)setExpression(custom)};
storeFace.textContent='记住当前表情';storeFace.onclick=()=>{custom=exprState.slice();recall.disabled=false;try{localStorage.setItem(key,JSON.stringify(custom));storeFace.title='已保存到当前浏览器'}catch(e){storeFace.title='当前页面内可调用，关闭后不保留'}};
ep.append(storeFace,recall);controls.prepend(ep);
document.getElementById('reset').addEventListener('click',()=>setExpression([0,0,0,0]));setExpression([0,0,0,0]);

// A short voluntary acting beat. Never write performance samples into the saved expression.
let reactionStart=null,reactionKind='smile',drawExpr=exprState.slice();
const beat=document.createElement('button');beat.id='reaction';beat.textContent='小动作 · 瞥一眼再偷笑';
const puzzled=document.createElement('button');puzzled.id='reaction2';puzzled.textContent='嗯？ · 慢半拍';
function startBeat(kind){if(reactionStart===null){reactionKind=kind;reactionStart=performance.now()}}
ep.insertBefore(beat,ep.children[1]);beat.after(puzzled);beat.onclick=()=>startBeat('smile');puzzled.onclick=()=>startBeat('huh');
document.addEventListener('input',()=>{reactionStart=null},true);
document.getElementById('reset').addEventListener('click',()=>{reactionStart=null});
for(const [btn] of exprBtns)btn.addEventListener('click',()=>{reactionStart=null});recall.addEventListener('click',()=>{reactionStart=null});
function performFace(now){
 drawExpr=exprState.slice();if(reactionStart===null)return;
 const t=(now-reactionStart)/1000;
 if(t>=2.20){reactionStart=null;return}
 const bump=(a,b,c,d)=>smooth(a,b,t)*(1-smooth(c,d,t));
 if(reactionKind==='huh'){
  // "Late to answer": gaze arrives before the tilt; only then does the
  // jaw part. Hold the slightly hooded lids through the reply, not a blink.
  const look=bump(.02,.20,1.52,2.05),lids=bump(.12,.40,1.44,1.94),
        tilt=bump(.26,.68,1.54,2.16),brow=bump(.17,.43,1.40,1.95),
        jaw=bump(.53,.87,1.48,1.93);
  vals[15]=mix(vals[15],-.92,look);vals[16]=mix(vals[16],.10,look);
  vals[0]=mix(vals[0],.71,tilt);vals[20]=mix(vals[20],-.47,tilt);
  vals[21]=mix(vals[21],.26,tilt);
  vals[4]=Math.max(vals[4],.46*lids);
  drawExpr[0]=mix(drawExpr[0],-.38,brow);drawExpr[1]=mix(drawExpr[1],.30,brow*.94);
  drawExpr[2]=mix(drawExpr[2],1,jaw);drawExpr[3]=mix(drawExpr[3],-.21,jaw);
  return
 }
 const gaze=bump(.00,.12,.91,1.40),ask=bump(.15,.43,1.00,1.55),lead=bump(.23,.61,1.33,2.14),lip=bump(.44,.83,1.35,1.91),soft=bump(.53,.78,1.22,1.67);
 const mv=(i,d,k)=>{vals[i]=mix(vals[i],d,k)};
 mv(15,.82,gaze*.91);mv(16,-.27,gaze*.76);mv(20,.35,lead*.90);mv(21,.15,lead*.80);mv(0,-.36,lead*.84);
 // Keep a deliberately closed eye shut, including when this beat overlaps a blink.
 vals[4]=Math.max(vals[4],.14*soft);
 drawExpr[0]=mix(drawExpr[0],.78,ask*.91);drawExpr[1]=mix(drawExpr[1],-.26,ask*.72);
 drawExpr[2]=mix(drawExpr[2],.66,lip*.94);drawExpr[3]=mix(drawExpr[3],.96,lip);
}
