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
