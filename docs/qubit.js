(() => {
'use strict';
// Orbit weights from C4slotmean and V5slotmean in research/certificates.json,
// rounded for plotting only. The verification package uses exact fractions.
const weights = {
  "V": {
    "000": 0.010611961373925907,
    "001": 0.0150226685188546,
    "002": 0.05530256525515501,
    "010": 0.013286096178491583,
    "020": 0.04298628216535277,
    "021": 0.040175570062986624,
    "022": 0.029780481436168318,
    "023": 0.006679193485141774,
    "024": 0.043316939327084594,
    "025": 0.011936526972560596,
    "0000": 0.0028914819240103335,
    "0001": 0.0043358968270687925,
    "0002": 0.019526742226634752,
    "0010": 0.005307620017476359,
    "0012": 0.026879261372258392,
    "0020": 0.01190909864303162,
    "0021": 0.030497455529452603,
    "0022": 0.020904408216872988,
    "0023": 0.00222607738484639,
    "0024": 0.017091930316067528,
    "0025": 0.036865407899069905,
    "0102": 0.02137661076349688,
    "0120": 0.0035340421969010088,
    "0201": 0.0005558630576978729,
    "0202": 0.022916696378437764,
    "0203": 0.0010781562293678694,
    "0204": 0.020940632261397456,
    "0205": 0.016519756993614156,
    "0211": 0.015643414876300464,
    "0212": 0.011750012596350584,
    "0214": 0.01903781118997749,
    "0215": 0.008748312761008169,
    "0220": 0.03085181647561002,
    "0221": 0.023202179440720307,
    "0222": 0.00537014286889669,
    "0223": 0.012940526496298907,
    "0224": 0.005533926410756279,
    "0225": 0.019088710994673273,
    "0230": 0.019608137063759613,
    "0234": 0.015235860876821088,
    "0235": 0.01908528401576084,
    "0240": 0.019542653414257823,
    "0241": 0.02218203566882647,
    "0242": 0.011394561956636908,
    "0243": 0.01856538335951863,
    "0244": 0.0061627478592142185,
    "0250": 0.010940937422618422,
    "0251": 0.020390238009839273,
    "0252": 0.0057673058622451,
    "0254": 0.0034599341281794775,
    "00025": 0.004949821664456867,
    "00125": 0.006436899983499859,
    "00211": 0.0001900465599545941,
    "00214": 0.009692894975706655,
    "00215": 0.0023132325891563224,
    "00224": 0.01011446128533139,
    "00240": 0.006259549274044823,
    "00241": 0.005735496773778085,
    "00253": 0.006134470412936388,
    "01021": 0.0041453856619645,
    "01112": 0.003109549987330825,
    "01200": 0.004960405353295699,
    "01211": 0.004680356104861977,
    "02022": 1.934042136118475e-05,
    "02034": 0.0006591135335882355,
    "02050": 0.0006890449798355379,
    "02052": 0.005650615177220432,
    "02112": 0.001653578673153103,
    "02113": 0.0033191560734287077,
    "02134": 0.0010685552344921138,
    "02204": 0.002769347366506614,
    "02213": 0.0039392512050958,
    "02220": 0.003966321101577821,
    "02250": 0.005032649253016057,
    "02251": 0.007731037593217492,
    "02311": 0.0016377067299512761,
    "02343": 0.008441807016127113,
    "02350": 0.00738653989564255,
    "02403": 0.0003195060834051255,
    "02431": 0.007073588628087537,
    "02433": 0.0034374112054212044,
    "02443": 0.00015148947417702012,
    "02512": 0.0007685348370838919,
    "02535": 0.0012618835931801134,
    "02552": 0.0018742438800406138,
    "02555": 0.0034693506563779845
  },
  "C": {
    "00": 0.020833333333333332,
    "01": 0.006944444444444444,
    "02": 0.05555555555555555,
    "0000": 0.020833333333333332,
    "0002": 0.05555555555555555,
    "0020": 0.027777777777777776,
    "0022": 0.013888888888888888,
    "0024": 0.027777777777777776,
    "0100": 0.006944444444444444,
    "0101": 0.027777777777777776,
    "0102": 0.05555555555555555,
    "0112": 0.05555555555555555,
    "0122": 0.013888888888888888,
    "0200": 0.027777777777777776,
    "0201": 0.027777777777777776,
    "0202": 0.08333333333333333,
    "0210": 0.027777777777777776,
    "0213": 0.05555555555555555,
    "0214": 0.027777777777777776,
    "0220": 0.027777777777777776,
    "0221": 0.1111111111111111,
    "0222": 0.027777777777777776,
    "0224": 0.05555555555555555,
    "0230": 0.05555555555555555,
    "0233": 0.027777777777777776,
    "0240": 0.027777777777777776,
    "0255": 0.027777777777777776
  }
};
const $ = (q) => document.querySelector(q);
const $$ = (q) => [...document.querySelectorAll(q)];
const figure = $('.orbit'), stage = $('.stage'), canvas = $('#qubit'), run = $('#run');
const chapters = $('.chapters'), sections = $$('.chapter');
const layer = document.createElement('canvas');
const base = layer.getContext('2d'), ctx = canvas.getContext('2d');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const W = 700, H = 580, cx = 350, cy = 287, radius = 212, tau = 2*Math.PI;
let paused = reduce.matches, visible = true, frame, lastTime, queued = false;
let scene = 'overview', type = 'V', byStep = true, compact, lap = .44;
let word, path, offPath;
const start = [.08,.17,Math.sqrt(1-.08**2-.17**2)];
const slope = .36, flat = Math.sqrt(1-slope*slope);
const axes = ['X','Y','Z'], labels = ['+X','−X','+Y','−Y','+Z','−Z'];
const colors = ['#9eedff','#b8c2ff','#bcfbeb'];

// Orthographic projection of an ideal pure state on a unit Bloch sphere.
// Positive depth is the near side. The camera is fixed across all examples.
function project([x,y,z]) {
  const t = .6*x + .8*y;
  return [cx + radius*(-.8*x+.6*y),cy + radius*(slope*t-flat*z),flat*t+slope*z];
}
function turn(p, label, fraction=1, error=0) {
  const angle = (type==='C'?Math.PI/2:Math.acos(-.6))+error;
  const a = (label%2?-1:1)*fraction*angle;
  const j = (Math.floor(label/2)+1)%3, k = (j+1)%3, q = p.slice();
  q[j] = p[j]*Math.cos(a)-p[k]*Math.sin(a);
  q[k] = p[j]*Math.sin(a)+p[k]*Math.cos(a);
  return q;
}
function trajectory(error) {
  const points=[start];
  for(const label of word) points.push(turn(points.at(-1),label,1,error));
  return (t)=>{
    if(t>=word.length)return project(points.at(-1));
    const i=Math.floor(t);
    return project(turn(points[i],word[i],t-i,error));
  };
}
function ball(c,x,y,r,color) {
  c.beginPath(); c.arc(x,y,r,0,tau); c.fillStyle=color;c.fill();
}
function ring(c,x,y,r,color,w=1) {
  c.beginPath(); c.arc(x,y,r,0,tau); c.strokeStyle=color;c.lineWidth=w;c.stroke();
}
function line(c,p,q,color,w=1) {
  c.beginPath(); c.moveTo(p[0],p[1]); c.lineTo(q[0],q[1]);
  c.lineWidth=w;c.strokeStyle=color;c.stroke();
}
function halo(c,x,y,r,color) {
  const g=c.createRadialGradient(x,y,0,x,y,r);
  g.addColorStop(0,color+'bb');g.addColorStop(.35,color+'35');g.addColorStop(1,color+'00');
  ball(c,x,y,r,g);
}
function strokePath(c,fn,from,to,n,color,size) {
  c.beginPath();
  for(let i=0;i<=n;i++){
    const [x,y]=fn(from+(to-from)*i/n);
    if(i===0)c.moveTo(x,y); else c.lineTo(x,y);
  }
  c.lineJoin='round';c.lineCap='round';c.strokeStyle=color;c.lineWidth=size;c.stroke();
}
function sphere() {
  let seed = 625;
  function random(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
  base.clearRect(0,0,W,H);
  halo(base,cx,cy,radius*1.39,'#4378e8');
  for(let i=0;i<770;i++){
    let x=random()*W, y=random()*H;
    const d=Math.hypot(x-cx,y-cy)/radius;
    if (d>1.04) {
      base.globalAlpha=(1-Math.min(1,d/1.63))*random();
      ball(base,x,y,.4+random()*1.5,'#cae7ff');
    }
  }
  base.globalAlpha=1;
  for(let i=0;i<120;i++) {
    const point = (d)=>[cx+(radius+d)*Math.cos(i*tau/120),cy+(radius+d)*Math.sin(i*tau/120)];
    line(base,point(15),point(i%10?19:27),i%10?'#86bdea65':'#a2dafbae',i%10?1.1:1.6);
  }
  ring(base,cx,cy,radius+11,'#92c5ff47');
  const shade=base.createRadialGradient(cx,cy,0,cx,cy,radius);
  for(const [f,color] of [[0,'#122041'],[.6,'#142a54'],[.85,'#1e4070'],[.975,'#2b5985'],[1,'#73c4eb']])shade.addColorStop(f,color);
  ball(base,cx,cy,radius,shade);
  const sheen = base.createLinearGradient(cx-120,cy-165,cx+120,cy+170);
  sheen.addColorStop(0,'#6ce2ff44');sheen.addColorStop(.5,'#121d4600');sheen.addColorStop(1,'#060a27ad');
  ball(base,cx,cy,radius,sheen);
  ring(base,cx,cy,radius,'#97e8ff',1.8);
  // Projected parallels and meridians. Sample points only on the front face.
  function grid(fn,bright) {
    let prev;
    base.beginPath();
    for(let i=0;i<=200;i++){
      const p=project(fn(tau*i/200));
      if(p[2]>=0){
        if(prev)base.lineTo(p[0],p[1]);else base.moveTo(p[0],p[1]);
      }
      prev=p[2]>=0;
    }
    base.strokeStyle=bright?'#97e7ff78':'#a2d6ff38';base.lineWidth=bright?1.45:.86;base.stroke();
  }
  for(let i=-5;i<=5;i++){
    const b=i*tau/24;
    grid(t=>[Math.cos(t)*Math.cos(b),Math.sin(t)*Math.cos(b),Math.sin(b)],i===0);
  }
  for(let i=0;i<12;i++){
    const a=i*tau/24;
    grid(t=>[Math.cos(t)*Math.cos(a),Math.cos(t)*Math.sin(a),Math.sin(t)],i%6===0);
  }
  base.textAlign='center';base.textBaseline='middle';
  base.font='italic '+(compact?34:25)+'px Georgia,serif';
  for(let k=0;k<3;k++){
    const point=(t)=>project([0,1,2].map(i=>i===k?t:0));
    const [dx,dy]=point(1), edge=(radius+34)/Math.hypot(dx-cx,dy-cy);
    base.setLineDash([4,7]);line(base,point(-edge),point(0),'#addefa78',1.4);base.setLineDash([]);
    line(base,point(0),point(edge),'#c7f9ffac',1.6);
    const [x,y]=point(edge);
    ball(base,x,y,3.2,'#cdefff');
    const [tx,ty]=point(edge*1.104);
    base.fillStyle=colors[k];base.fillText(axes[k].toLowerCase(),tx,ty);
  }
}

// The 24 proper signed axis relabelings. Combine identical projected states
// before plotting, to give only one marker for coincident ideal endpoints.
const mixes = {};
function endpoints() {
  if(!mixes[type]) {
    const points=new Map();
    for(let i=0;i<6;i++)for(let j=0;j<6;j++){
      const x=i>>1,y=j>>1;
      if(x===y)continue;
      const k=2*(3-x-y)+(((y-x+3)%3===2)^(i%2)^(j%2));
      const perm=[i,i^1,j,j^1,k,k^1];
      for(const [digits,w] of Object.entries(weights[type])){
        let p=start;
        for(const digit of digits)p=turn(p,perm[digit]);
        const id=p.map(v=>Math.round(v*1e8)).join(',');
        const entry=points.get(id)||{p:project(p),mass:0};
        entry.mass+=w/24;points.set(id,entry);
      }
    }
    mixes[type]=[...points.values()].sort((a,b)=>a.p[2]-b.p[2]);
  }
  for(const {p:[x,y,d],mass} of mixes[type]){
    const r=(compact?2.5:1.6)+Math.pow(mass,.4)*22;
    if(d>=0)halo(base,x,y,r*3,'#5bddff');
    ball(base,x,y,r,d>=0?'#9dffff':'#6abde5ba');
    if(d>=0)ring(base,x,y,r,'#e4faff',1);
  }
}
function prepare() {
  // Positive-weight members of the actual optimal ensembles.
  word = type==='C'?[2,4,1,1]:scene==='limit'&&!byStep?[1,2,2,0]:[1,1,5,5,3];
  path=trajectory(0); offPath=trajectory(Math.PI/20);
  sphere();
  if(scene==='mix')endpoints();
  if(scene==='error'){
    strokePath(base,offPath,0,word.length,350,'#ff8fb84d',8);
    strokePath(base,offPath,0,word.length,350,'#ffa2c3',compact?4:2.7);
    const [x,y]=offPath(word.length);
    ring(base,x,y,8,'#ffa0c6',2.6);
  }
  base.globalAlpha=scene==='mix'?.35:1;
  strokePath(base,path,0,word.length,350,'#0d1a42a8',8);
  strokePath(base,path,0,word.length,350,'#ffbe6955',6);
  for(let i=0;i<word.length*10;i++) {
    const depth=path((i+.5)/10)[2];
    strokePath(base,path,i/10,(i+1)/10,9,depth>0?'#ffda99':'#d79e65',compact?4:2.8);
  }
  for(let i=0;i<=word.length;i++){
    const [x,y]=path(i);
    halo(base,x,y,21,'#ffc278');
    ball(base,x,y,compact?8:6,'#192543');
    ring(base,x,y,compact?8:6,'#ffda9e',2);
    ball(base,x,y,compact?4:3,'#ffedcd');
  }
  base.globalAlpha=1;
  draw();
}
function draw() {
  ctx.clearRect(0,0,W,H);ctx.drawImage(layer,0,0,W,H);
  const n=word.length, t=Math.min(lap,n), step=Math.floor(t), f=t-step;
  const pos=step+f*f*(3-2*f), [x,y]=path(pos);
  const factor=compact?1.32:1;
  const beam=ctx.createLinearGradient(cx,cy,x,y);
  beam.addColorStop(0,'#ffdaa980');beam.addColorStop(1,'#fff0c5');
  line(ctx,[cx,cy],[x,y],'#ffbb6850',10*factor);
  line(ctx,[cx,cy],[x,y],beam,3.5*factor);
  const a=Math.atan2(y-cy,x-cx);
  if(Math.hypot(x-cx,y-cy)>46){
    ctx.save();ctx.translate(x,y);ctx.rotate(a);
    ctx.scale(factor,factor);ctx.beginPath();ctx.moveTo(-6,0);ctx.lineTo(-30,8);ctx.lineTo(-30,-8);ctx.closePath();
    ctx.fillStyle='#ffe5a8';ctx.fill();ctx.restore();
  }
  ball(ctx,cx,cy,5*factor,'#fff8df');
  strokePath(ctx,path,Math.max(0,pos-.29),pos,24,'#fff9d0',4*factor);
  halo(ctx,x,y,48*factor,'#ffb15b');
  ring(ctx,x,y,14*factor,'#fff2c8bf',1.3);
  ball(ctx,x,y,8*factor,'#fffde5');
  if(scene==='error'){
    const [u,v]=offPath(pos);
    halo(ctx,u,v,24*factor,'#ff719d');
    ball(ctx,u,v,6*factor,'#ffd2e3');
  }
}
function caption() {
  const n=word.length,angle=type==='C'?'90°':'126.9°';
  const captions = {
    overview:'One possible run · '+n+' pulses of '+angle,
    error:'Gold is the target · Pink overshoots by 9°',
    mix:'Blue dots show where the arrow could end up',
    limit:'Longest run · '+n+' pulses of '+angle
  };
  $('.note').textContent=captions[scene];
  canvas.setAttribute('aria-label',captions[scene]+'. The illustrated sequence is '+word.map(i=>labels[i]).join(', ')+'.');
  for(const b of $$('[data-turn]'))b.setAttribute('aria-pressed',String(type===b.dataset.turn));
  for(const b of $$('[data-error]'))b.setAttribute('aria-pressed',String(byStep===(b.dataset.error==='slot')));
  $('#outcome').textContent='For angle and axis errors, quarter-turns need up to 4 pulses. V turns need up to '+(byStep?5:4)+'.';
}
function reset() {
  lap=.44;prepare();caption();
}
// Each row gives the probabilities of lengths 3, 4 and 5. These are sums
// of the matching certificate weights, rounded to five decimal places in %.
function chart(objective) {
  const values=objective==='mean'?[26.90983,58.98591,14.10426]:[1.92879,95.16794,2.90327];
  let mean=0;
  for(const [i,row] of $$('.bars div').entries()){
    const pct=values[i];
    mean+=(i+3)*pct/100;
    row.querySelector('i').style.setProperty('--p',pct+'%');
    row.querySelector('strong').textContent=pct.toFixed(1)+'%';
  }
  $('#mean').textContent=mean.toFixed(3)+' pulses per run on average';
  for(const b of $$('[data-cost]'))b.setAttribute('aria-pressed',String(b.dataset.cost===objective));
}
for(const b of $$('[data-cost]'))b.addEventListener('click',()=>chart(b.dataset.cost));
chart('mass');
function tick(now) {
  if(lastTime!==undefined)lap=(lap+Math.min(now-lastTime,66)/1420)%(word.length+.68);
  lastTime=now;draw();
  frame=requestAnimationFrame(tick);
}
function playback() {
  cancelAnimationFrame(frame);lastTime=undefined;
  run.title=paused?'Play animation':'Pause animation';
  run.setAttribute('aria-label',run.title);run.classList.toggle('still',paused);
  if(!paused&&visible&&!document.hidden)frame=requestAnimationFrame(tick);
}
let pin=0, full=0;
function sync(){
  queued=false;
  const top=sections[0].getBoundingClientRect().top;
  if(pin>0)stage.style.setProperty('--size',Math.round(Math.max(pin,Math.min(full,top)))+'px');
  figure.classList.toggle('pinned',pin>0&&top<=full+1);
  const focus=pin+(innerHeight-pin)*(pin?.26:.36);
  let next='overview';
  for(const section of sections)if(section.getBoundingClientRect().top<=focus)next=section.dataset.scene;
  if(next!==scene){scene=next;reset()}
}
function measure(){
  pin=parseFloat(getComputedStyle(sections[0]).scrollMarginTop)||0;
  full=pin+parseFloat(getComputedStyle(chapters).paddingTop);
  if(!pin)stage.style.removeProperty('--size');
  const width=Math.round(figure.clientWidth*Math.min(devicePixelRatio||1,2.3)*1.12);
  const small=pin>0||figure.clientWidth<440;
  if(width>0&&(canvas.width!==width||compact!==small)){
    compact=small;
    for(const c of [canvas,layer]){
      c.width=width;c.height=Math.round(width*H/W);
      c.getContext('2d').setTransform(width/W,0,0,c.height/H,0,0);
    }
    prepare();caption();
  }
  sync();
}
run.addEventListener('click',()=>{paused=!paused;playback()});
for(const btn of $$('[data-turn]'))btn.addEventListener('click',()=>{type=btn.dataset.turn;reset()});
for(const btn of $$('[data-error]'))btn.addEventListener('click',()=>{byStep=btn.dataset.error==='slot';reset()});
reduce.addEventListener('change',()=>{paused=reduce.matches;playback()});
document.addEventListener('visibilitychange',playback);
window.addEventListener('scroll',()=>{if(!queued){queued=true;requestAnimationFrame(sync)}},{passive:true});
window.addEventListener('resize',measure);
window.addEventListener('pageshow',measure);
new ResizeObserver(()=>requestAnimationFrame(measure)).observe(figure);
new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;playback()}).observe(canvas);
document.fonts.ready.then(measure);
measure();playback();
})();
