// A trefoil tube with a moving frame. All points are generated locally.
(()=>{
const c=document.querySelector('#knot'),ctx=c.getContext('2d'),button=document.querySelector('#pause');
const tau=Math.PI*2, {sin,cos}=Math;
const path=t=>[sin(t)+2*sin(2*t),cos(t)-2*cos(2*t),-sin(3*t)*1.23];
const unit=v=>{const n=Math.hypot(...v);return v.map(x=>x/n);};
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x];
const points=[];
for(let i=0;i<420;i++){
  const t=tau*i/420,p=path(t),u=unit(path(t+.001).map((x,k)=>x-p[k])),v=unit(cross(u,[0,0,1])),w=cross(u,v);
  for(let j=0;j<88;j++){
    const a=tau*j/88+t*1.5,r=.75+.115*cos(3*t)+.035*sin(7*a+6*t);
    points.push([...p.map((x,k)=>x+r*(v[k]*cos(a)+w[k]*sin(a))),j%11===0]);
  }
}
let angle=-.15,tilt=-.39,spin=-.39,drag=null,clock=0,prev=0,paused=matchMedia('(prefers-reduced-motion:reduce)').matches,shown=true;
let W,H,dpr,raf;
const lightInks=['#aaa5fb','#9994fa','#8a83fb','#776afb','#6655f6','#5444f4','#4235ed','#3526e0','#2419ce','#1c10bc'];
const darkInks=['#403399','#5242bb','#6753d9','#795ef2','#8874ff','#9487ff','#9c98ff','#abb0ff','#c0c7ff','#d5e2ff'];
new MutationObserver(()=>{if(W)draw();}).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
function draw(){
  const inks=document.documentElement.dataset.theme==='dark'?darkInks:lightInks;
  const a=angle+.19*sin(clock),b=tilt+.24*sin(clock*.67),s=spin+.1*sin(clock*.58);
  const ca=cos(a),sa=sin(a),cb=cos(b),sb=sin(b),cs=cos(s),ss=sin(s);
  let minX=9,minY=9,maxX=-9,maxY=-9;
  const layers=inks.map(()=>[]);
  for(let i=0;i<points.length;i++){
    const [x,y,z,bold]=points[i],u=x*ca+z*sa,v=z*ca-x*sa,Y=y*cb-v*sb,Z=y*sb+v*cb;
    const f=12/(12-Z),qx=(u*cs-Y*ss)*f,qy=(u*ss+Y*cs)*f;
    minX=Math.min(minX,qx);maxX=Math.max(maxX,qx);minY=Math.min(minY,qy);maxY=Math.max(maxY,qy);
    const bucket=Math.max(0,Math.min(9,Math.floor(Z*1.85+5)));
    layers[bucket].push(qx,qy,bold);
  }
  const scale=Math.min(W*.95/(maxX-minX),H*.85/(maxY-minY));
  const dx=W/2-(minX+maxX)*scale/2,dy=H/2-(minY+maxY)*scale/2;
  ctx.clearRect(0,0,W,H);
  for(let k=0;k<layers.length;k++){
    const ps=layers[k];
    ctx.fillStyle=inks[k];
    const r=Math.max(.85,scale*(.015+k*.0016));
    for(let i=0;i<ps.length;i+=3){
      const size=r*(ps[i+2]?1.6:1);
      ctx.fillRect(ps[i]*scale+dx,ps[i+1]*scale+dy,size,size);
    }
  }
}
function frame(t){
  if(!paused && !drag && shown && !document.hidden && t-prev>57){
    clock+=Math.min(100,t-prev)*.00055;prev=t;draw();
  }
  if(!paused&&shown)raf=requestAnimationFrame(frame);
}
function update(){
  cancelAnimationFrame(raf);
  button.classList.toggle('off',paused);
  button.setAttribute('aria-label',paused?'Play animation':'Pause animation');
  if(!paused&&shown)raf=requestAnimationFrame(frame);
}
new ResizeObserver(()=>{
  const size=c.getBoundingClientRect();W=size.width;H=size.height;dpr=Math.min(devicePixelRatio||1,2);
  c.width=W*dpr;c.height=H*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);draw();
}).observe(c);
new IntersectionObserver(entries=>{shown=entries[0].isIntersecting;update();}).observe(c);
button.onclick=()=>{paused=!paused;update();};
c.onpointerdown=e=>{drag=[e.clientX,e.clientY,angle,tilt];c.setPointerCapture(e.pointerId);};
c.onpointermove=e=>{if(drag){angle=drag[2]+(e.clientX-drag[0])*.009;tilt=drag[3]+(e.clientY-drag[1])*.009;draw();}};
c.onlostpointercapture=()=>{drag=null;};
update();
})();
