// Ppomo v3 | p5.js 1.11.3
// Ppomo · ICM Final. Canvas 2D, p5.js 1.11.3. No meshes or image frames.
// 1 / 2 compare solvers. Space or tap squeezes. Drag to turn.
// R reset, V show spring samples, C camera, M sound, Z zero the sensor.
p5.disableFriendlyErrors = true;
const $ = id => document.getElementById(id);
const clamp = (v,lo=0,hi=1) => Math.max(lo,Math.min(hi,v));
const N = 32, TAU2 = Math.PI*2;
let springs=true, guide=false, ring=[], tick=0, lag=0;
let air=0, pressure=0, count=0, squeeze=0, speed=0, last=0, hold=null;
let yaw=.69, pitch=.20, muted=false, drag=null, audio;
let sheet, field, relief, localX, localY, angles, bounds;
const W=540,H=374, U=2.95, CX=W/2,CY=H/2;

// A normalized radial ring drives a whole family of projected circles.
// Each spring has one degree of freedom. Its vectors all lie on its ray.
class Spring {
  constructor(i){
    this.angle=i*TAU2/N;
    this.axis=p5.Vector.fromAngle(this.angle);
    this.pos=this.axis.copy();
    this.vel=createVector();
    this.acc=createVector();
    this.r=1;
  }
  update(force){
    const a=this.angle;
    const sway=.012*Math.sin(tick*.072+3*a)+.006*Math.sin(tick*.11-2*a);
    const strain=force*(.19*Math.cos(2*a)+.04*Math.sin(a));
    const target=1+.115*pressure+strain+sway;
    const k=.105+.027*Math.sin(a+.3);
    this.acc.set(this.axis).mult(k*(target-this.r));
    this.vel.add(this.acc).mult(.86);
    this.pos.add(this.vel);
    this.r=clamp(this.pos.dot(this.axis),.60,1.38);
    this.pos.set(this.axis).mult(this.r);
  }
}
function beginPress(source,strength=1){
  if(hold)return;
  hold={source,strength,start:performance.now(),peak:strength};
  count++; last=hold.start;
  speed+=.029*strength;
  ring.forEach(v=>v.vel.add(v.axis.copy().mult(.038*Math.cos(2*v.angle)*strength)));
  tone(365+310*pressure,.14,1.5);
  $('squeeze').classList.add('held');
}
function endPress(source){
  if(!hold || hold.source!==source)return;
  last=performance.now();
  const duration=clamp((last-hold.start)/950);
  const before=air;
  air=clamp(air+.105+hold.peak*(.043+.135*duration));
  if(air===1 && before<1){tone(660,.22,1,.05);tone(990,.32,1,.17)}
  hold=null;
  $('squeeze').classList.remove('held');
}
let impulse=0;
function step(){
  tick++;
  if(!hold && performance.now()-last>3000) air=Math.max(0,air-.001);
  pressure+=(air-pressure)*.065;
  const force=Math.max(hold?hold.strength:0,impulse);
  impulse*=.79;
  // Baseline oscillator, advanced at 60 fixed steps per second.
  speed=(speed+(.24*force-squeeze)*.15)*.82;
  squeeze+=speed;
  ring.forEach(v=>v.update(force));
}
function press(source,strength=1){
  if(!hold){impulse=strength;beginPress(source,strength)}
}
function resetToy(){
  hold=null; last=air=pressure=count=squeeze=speed=impulse=lag=tick=0;
  yaw=.69;pitch=.20;guide=false;
  ring=Array.from({length:N},(_,i)=>new Spring(i));
  $('squeeze').classList.remove('held');
}
function choose(b){
  springs=b;
  [['springMode',b],['scaleMode',!b]].forEach(([id,on])=>{
    $(id).classList.toggle('on',on);$(id).setAttribute('aria-pressed',on);
  });
}
function unlock(){
  if(muted)return;
  audio ||= typeof getAudioContext==='function'?getAudioContext():new AudioContext();
  if(audio.state==='suspended')audio.resume();
}
function tone(hz,duration,ratio=1,delay=0){
  if(muted || !audio)return;
  const t=audio.currentTime+delay, o=audio.createOscillator(), g=audio.createGain();
  o.frequency.setValueAtTime(hz,t);
  o.frequency.exponentialRampToValueAtTime(hz*ratio,t+duration);
  g.gain.setValueAtTime(.0001,t);
  g.gain.exponentialRampToValueAtTime(.11,t+.012);
  g.gain.exponentialRampToValueAtTime(.0001,t+duration);
  o.connect(g);g.connect(audio.destination);o.start(t);o.stop(t+duration);
}
function setup(){
  const themeNode=document.createElement('style');
  themeNode.textContent=PPOMO_CSS;
  document.head.appendChild(themeNode);
  document.body.insertAdjacentHTML('beforeend',PPOMO_UI);
  pixelDensity(1);
  const canvas=createCanvas(windowWidth,windowHeight).elt;
  sheet=createImage(W,H);
  [field,relief,localX,localY,angles]=Array.from({length:5},()=>new Float32Array(W*H));
  angles.forEach((_,p)=>{const j=Math.floor(p/W),i=p%W;
    angles[j*W+i]=(N+Math.atan2((j-CY)*1.7,i-CX)*N/TAU2)%N;
  });
  resetToy();choose(true);
  $('springMode').onclick=()=>choose(true);
  $('scaleMode').onclick=()=>choose(false);
  $('reset').onclick=resetToy;
  $('camera').onclick=toggleCamera;
  $('sound').onclick=()=>{
    muted=!muted;
    $('waves').setAttribute('d',muted?'M16 9l6 6m0-6-6 6':'M16 8q3 4 0 8M19 5q6 7 0 14');
    if(!muted){unlock();tone(520,.12,1.24)}
  };
  canvas.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0)return;
    unlock();canvas.setPointerCapture(e.pointerId);
    drag={x:e.clientX,y:e.clientY,yaw,pitch,moved:false};
  };
  canvas.onpointermove=e=>{
    if(!drag||!e.isPrimary)return;
    const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
    if(Math.hypot(dx,dy)>5)drag.moved=true;
    if(drag.moved){yaw=drag.yaw+dx*.012;pitch=clamp(drag.pitch+dy*.005,-.08,.61)}
  };
  canvas.onpointerup=e=>{
    if(!e.isPrimary)return;
    if(drag&&!drag.moved){press('tap');endPress('tap')}
    drag=null;
  };
  canvas.onpointercancel=()=>drag=null;
  const btn=$('squeeze');
  btn.onpointerdown=e=>{unlock();btn.setPointerCapture(e.pointerId);press('button')};
  btn.onlostpointercapture=()=>endPress('button');
  btn.onclick=e=>{if(e.detail===0){unlock();press('button');endPress('button')}};
  window.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.metaKey||e.altKey)return;
    if(e.code==='Space')e.preventDefault();
    if(e.repeat)return;
    switch(e.code){
      case 'Space':unlock();press('key');break;
      case 'Digit1':choose(false);break;
      case 'Digit2':choose(true);break;
      case 'KeyV':guide=!guide;break;
      case 'KeyR':resetToy();break;
      case 'KeyC':toggleCamera();break;
      case 'KeyM':$('sound').click();break;
      case 'KeyZ':zero=null;endPress('ble');break;
    }
  });
  window.addEventListener('keyup',e=>{if(e.code==='Space')endPress('key')});
  window.addEventListener('blur',()=>{drag=null;if(hold)endPress(hold.source)});
  if(window.top===window && location.protocol!=='file:' && navigator.bluetooth && !location.hostname.includes('p5js.org')){
    $('device').hidden=false;$('device').onclick=bluetooth;
  }
}
function windowResized(){resizeCanvas(windowWidth,windowHeight)}

// Body measurements in mm. x = side, z = forward, h = height.
// Project each center to an ellipse; depth only affects the painted relief.
function project(x,z,h,a,b){
  const depth=z*Math.cos(a)-x*Math.sin(a), k=1+depth*.00072;
  return [(x*Math.cos(a)+z*Math.sin(a))*k,
    ((25-h)*Math.cos(b)+depth*Math.sin(b))*k, depth,k];
}
function parts(a,b){
  const cheeks=clamp(pressure*3),belly=clamp(pressure*3-1),rump=clamp(pressure*3-2);
  const balls=[];
  function ball(x,z,h,rx,rz,ry,blend){
    const [px,py,d,k]=project(x,z,h,a,b);
    const u=rx*Math.cos(a), v=rz*Math.sin(a);
    const w=Math.hypot(u,v);
    const l=rx*rz/w;
    balls.push({px,py,d,rx:w*k,ry:Math.hypot(ry*Math.cos(b),l*Math.sin(b))*k,l,blend});
  }
  ball(0,-19,26+2*rump,36+4*rump,35+3*rump,26+2*rump,7);
  ball(0,3,21,34+5*belly,37,20+2*belly,8);
  ball(0,32,20,31,24,19,6);
  [-1,1].forEach(s=>{
    ball(s*(17+2*cheeks),34,16,12+4*cheeks,16,13+2*cheeks,6);
    ball(s*15,30,39,6.6,5.9,8.6,3.5);
    ball(s*21,32,6,7.6,10,6.5,3.6);
    ball(s*24,-32,6,8,11,6,3.8);
  });
  return balls.sort((u,v)=>u.d-v.d);
}
// Smooth union of ellipse distance fields. A second scalar field is a
// convex paint surface for highlights, not a collision mesh or a ray cast.
function paintBody(a,b){
  const balls=parts(a,b);
  field.fill(100);relief.fill(-200);
  let left=W,right=0,top=H,bottom=0;
  angles.forEach((f0,p)=>{
    const f=angles[p],i=f|0;
    const r=springs?ring[i].r+(ring[(i+1)%N].r-ring[i].r)*(f-i):1;
    localX[p]=(p%W-CX)/(U*r);
    localY[p]=(((p/W)|0)-CY)/(U*r);
  });
  balls.forEach(ball=>{
    const {px,py,d,rx,ry,l,blend}=ball;
    const x0=Math.max(0,Math.floor(CX+U*(px-rx-8)-Math.abs(px-rx)*U*.45));
    const x1=Math.min(W,Math.ceil(CX+U*(px+rx+8)+Math.abs(px+rx)*U*.45));
    const y0=Math.max(0,Math.floor(CY+U*(py-ry-7)-Math.abs(py-ry)*U*.45));
    const y1=Math.min(H,Math.ceil(CY+U*(py+ry+7)+Math.abs(py+ry)*U*.45));
    visitRange(y0,y1,j=>visitRange(j*W+x0,j*W+x1,p=>{
      const x=(localX[p]-px)/rx,y=(localY[p]-py)/ry;
      const q=x*x+y*y,dist=(Math.sqrt(q)-1)*Math.min(rx,ry);
      if(dist>10)return;
      const old=field[p], h=Math.max(blend-Math.abs(old-dist),0);
      field[p]=Math.min(old,dist)-h*h/(4*blend);
      const z=d*.39+l*(1-.57*q)-Math.max(0,q-.62)**2*l*1.55;
      const prev=relief[p],m=Math.max(0,12-Math.abs(prev-z));
      relief[p]=Math.max(prev,z)+m*m/48;
    }));
  });
  sheet.loadPixels();
  const rgba=sheet.pixels;rgba.fill(0);
  const lightX=-.48+.35*squeeze;
  visitRange(W,W*(H-1),p=>{const i=p%W,j=Math.floor(p/W); if(i===0||i===W-1)return;
    const edge=-field[p];
    if(edge<-.22)return;
    left=Math.min(left,i);right=Math.max(right,i);top=Math.min(top,j);bottom=Math.max(bottom,j);
    const rim=1/(1+Math.max(0,edge)*.76);
    const nx=(relief[p-1]-relief[p+1])*.5*U+(field[p+1]-field[p-1])*rim*U;
    const ny=(relief[p-W]-relief[p+W])*.5*U+(field[p+W]-field[p-W])*rim*U;
    const iz=1/Math.sqrt(1+nx*nx+ny*ny),x=nx*iz,y=ny*iz;
    const diffuse=clamp(.48-.27*x-.52*y+.17*iz);
    const spot=clamp(1-((x-lightX)**2*1.45+(y+.62)**2*3));
    const shine=spot**6*17+spot**36*46;
    const reflect=clamp(1-Math.abs(y-.72)*6)*clamp(edge*.44);
    const crescent=clamp(x*.65+y*.8)*clamp(1-Math.abs(edge-2.1)*.46);
    const shadow=clamp(x*.62+y*.78)*(1-rim);
    const tint=shine+reflect*19+crescent*49-rim*42-shadow*18;
    const k=p*4;
    rgba[k]=236+22*diffuse+tint;
    rgba[k+1]=166+61*diffuse+tint-9*pressure;
    rgba[k+2]=193+45*diffuse+tint+6*rim;
    rgba[k+3]=clamp(.5+edge*U)* (224+30*rim);
  });
  sheet.updatePixels();
  bounds={left,right,top,bottom};
}


// The plate is rigid in spring mode. Its side edge stays visible in profile.
function plate(a,b){
  const c=Math.cos(a),s=Math.sin(a);
  if(c<-.12)return;
  const [x,y]=project(0,53,18,a,b);
  const context=drawingContext;
  context.save();
  const f=(N+Math.atan2(y*1.7,x)*N/TAU2)%N, i=f|0;
  const r=springs?ring[i].r+(ring[(i+1)%N].r-ring[i].r)*(f-i):1;
  context.translate(x*r*.973,y*r-1.8-(springs?4*squeeze:0));
  context.globalAlpha=clamp((c+.12)*7);
  context.transform(.14+.86*Math.max(0,c),-s*Math.sin(b),-.105*s,Math.cos(b),0,0);
  const outline=new Path2D('M -23 3 Q -23 -13 -13 -13.6 Q 0 -14.6 13 -13.6 Q 23 -13 23 3 Q 23 14 14 14 Q 0 13.2 -14 14 Q -23 14 -23 3Z');
  context.fillStyle='#a4526259';
  context.translate(-s*2,1);context.fill(outline);context.translate(s*2,-1);
  context.fillStyle='#ebcebc';context.fill(outline);
  context.translate(1.25*s,0);
  const cream=context.createRadialGradient(-6,-10,2,0,0,26);
  cream.addColorStop(0,'#fffef3');cream.addColorStop(.73,'#fff3e1');cream.addColorStop(1,'#efd7c2');
  context.fillStyle=cream;context.fill(outline);
  context.scale(clamp(c*3),1);
  function oval(px,py,rx,ry,col){
    context.beginPath();context.ellipse(px,py,rx,ry,0,0,TAU2);context.fillStyle=col;context.fill();
  }
  const blink=tick%225;
  [-1,1].forEach(side=>{
    const ex=12.5*side;
    oval(ex*1.18,4.2,3.35,1.5,'#ffb9af99');
    oval(ex,-.8,1.95,blink>218?.34:2.2,'#403446');
    if(blink<=218)oval(ex-.48,-1.48,.52,.55,'#ffffffce');
  });
  oval(0,1.4,1.62,1.15,'#534051');
  context.lineWidth=1.25;context.strokeStyle='#483849';context.lineCap='round';
  context.stroke(new Path2D('M0 2L0 3.3M-3.5 3.1C-3.2 5.25 -.5 5.25 0 3.15C.5 5.25 3.2 5.25 3.5 3.1'));
  context.restore();
}
function shadowAt(w,a,b){
  const ctx=drawingContext;
  ctx.save();
  ctx.translate(0,-w*.33*Math.abs(Math.sin(b))-.3);
  ctx.rotate(-Math.sin(2*a)*b*.68);
  ctx.scale(w*(.60+squeeze*.38),w*(.095+.41*Math.abs(Math.sin(b))));
  const g=ctx.createRadialGradient(0,0,0,0,0,1);
  g.addColorStop(0,'#ffc7cd');g.addColorStop(.38,'#bb7995a0');g.addColorStop(.73,'#c792a750');g.addColorStop(1,'#c792a700');
  ctx.globalAlpha=.82-squeeze;ctx.fillStyle=g;ctx.fillRect(-1,-1,2,2);ctx.restore();
  // Follow the actual bottom edge so the feet stay in contact as they wobble.
  ctx.save();
  ctx.translate((bounds.left+bounds.right-2*CX)/(2*U),-.3);
  ctx.scale(w*.52,w*.046);
  const contact=ctx.createRadialGradient(0,0,0,0,0,1);
  contact.addColorStop(0,'#85395750');contact.addColorStop(1,'#ad627e00');
  ctx.fillStyle=contact;ctx.fillRect(-1,-1,2,2);ctx.restore();
}
function showRing(){
  noFill();stroke('#754ab3');strokeWeight(.36);
  const points=ring.map(v=>{
    const dx=v.axis.x,dy=v.axis.y/1.7;
    let x,y;
    raySteps.some(r=>{
      x=dx*r;y=dy*r;
      if(field[Math.round(CY+y*U)*W+Math.round(CX+x*U)]<0)return true;
    });
    return [x,y];
  });
  beginShape();points.forEach(pt=>vertex(...pt));endShape(CLOSE);
  fill('#fff');points.forEach(pt=>circle(...pt,1.65));
}
function draw(){
  clear();
  lag+=Math.min(deltaTime,84);
  visitRange(0,Math.floor(lag/(1000/60)),()=>{step();lag-=1000/60});
  const pose=cameraFrame();
  if(video&&!pose&&video.elt.readyState>=2){
    // Leave the preview unobstructed while looking for a face.
    updateMeter();return;
  }
  const a=yaw+(pose?pose.turn-.69:0), b=pitch;
  paintBody(a,b);
  const compact=width<=970&&height>500;
  const room=height-(compact?224:height<=500?125:212);
  let unit=Math.min(width/178,Math.max(1.35,room/107),7.8);
  let ground=height*.45+(compact?-22:0)+unit*31;
  if(height>500&&width<=580)ground=Math.min(height*.48+unit*28,height*.69);
  let center=width*.5;
  if(pose){
    unit=Math.min(pose.w/81,width/160,Math.max(.65,(pose.y-8)/86));
    ground=Math.max(pose.y,unit*75);center=pose.x;
  }
  push();translate(center,ground);
  if(pose)rotate(pose.roll);
  scale(unit);
  const grow=1+pressure*.115;
  const sy=1-clamp(squeeze,-.16,.32);
  const sx=1/sy;
  const w=(bounds.right-bounds.left)/U;
  shadowAt(w,a,b);
  if(!springs)scale(sx*grow,sy*grow);
  translate(0,(CY-bounds.bottom)/U);
  image(sheet,-CX/U,-CY/U,W/U,H/U);
  ears(a,b);
  plate(a,b);
  if(guide&&springs)showRing();
  pop();
  updateMeter();
}
function updateMeter(){
  $('count').textContent=count;
  $('noun').textContent=count===1?'squeeze':'squeezes';
  $('amount').textContent=Math.round(pressure*100)+'%';
  $('fill').style.width=(pressure*100)+'%';
}

// Camera processing adapted from Ppomo Puff Cam. Mirror only at display time.
const CHEEK_POINTS=[[50,123,147,187],[280,352,376,411]], FACE_EDGES=[234,454];
class Cheek{
  constructor(ids){this.ids=ids}
  bend(frame,src,points,r){
    const x0=this.ids.reduce((sum,i)=>sum+points[i].x,0)/4;
    const y0=this.ids.reduce((sum,i)=>sum+points[i].y,0)/4;
    visitRange(Math.max(0,Math.floor(y0-r)),Math.ceil(Math.min(frame.height,y0+r)),y=>
      visitRange(Math.max(0,Math.floor(x0-r)),Math.ceil(Math.min(frame.width,x0+r)),x=>{
        const dx=x-x0,dy=y-y0,t=Math.hypot(dx,dy)/r;
        if(t>=1)return;
        const k=t**(.22*pressure);
        const from=4*(Math.round(y0+dy*k)*frame.width+Math.round(x0+dx*k));
        const to=4*(y*frame.width+x);
        [0,1,2].forEach(j=>frame.pixels[to+j]=src[from+j]);
      }));
  }
}
const cheeks=CHEEK_POINTS.map(ids=>new Cheek(ids));
let video,mesh,points=null,tracked=null,seen=0,stream,loading=false,modelPromise;
function loadFaceTracker(){
  if(!modelPromise)modelPromise=new Promise((resolve,reject)=>{
    const start=()=>{
      const m=ml5.faceMesh({maxFaces:1,refineLandmarks:false,flipped:false},()=>resolve(m));
    };
    if(window.ml5)return start();
    const script=document.createElement('script');
    script.src='https://cdn.jsdelivr.net/npm/ml5@1.2.1/dist/ml5.min.js';
    script.onload=()=>{try{start()}catch(e){reject(e)}};
    script.onerror=reject;document.head.appendChild(script);
  });
  return modelPromise;
}
function stopCamera(){
  if(mesh&&video)mesh.detectStop();
  if(stream)stream.getTracks().forEach(t=>t.stop());
  if(video)video.remove();
  stream=video=points=tracked=null;seen=-1e6;
  $('camera').classList.remove('on');document.body.classList.remove('live');
  $('status').textContent='';
}
async function toggleCamera(){
  if(loading)return;
  if(video)return stopCamera();
  loading=true;
  $('status').textContent='Allow camera access to try Ppomo on your head.';
  try{
    stream=await navigator.mediaDevices.getUserMedia({video:{width:640,height:480},audio:false});
    $('status').textContent='Loading FaceMesh…';
    mesh=await Promise.race([loadFaceTracker(),new Promise((_,reject)=>setTimeout(()=>reject(Error('FaceMesh timeout')),32000))]);
    video=createVideo([]);video.hide();video.elt.muted=true;video.elt.playsInline=true;
    video.elt.srcObject=stream;
    await video.elt.play();
    video.size(video.elt.videoWidth,video.elt.videoHeight);
    mesh.detectStart(video,faces=>{
      if(faces.length){points=faces[0].keypoints;seen=performance.now()}
    });
    $('camera').classList.add('on');document.body.classList.add('live');
  }catch(e){
    console.warn(e);modelPromise=null;stopCamera();
    $('status').textContent='Camera unavailable. Check permission and internet, or play with Space.';
  }finally{loading=false}
}
function cameraFrame(){
  if(!video||video.elt.readyState<2)return null;
  const vw=video.width,vh=video.height,k=height*.91/vh;
  const ox=(width-vw*k)/2,oy=height*.09;
  const valid=points && performance.now()-seen<550;
  let span=0;
  if(valid){
    span=Math.abs(points[FACE_EDGES[1]].x-points[FACE_EDGES[0]].x);
    if(pressure>.01&&span>0){
      video.loadPixels();const src=video.pixels.slice();
      cheeks.forEach(cheek=>cheek.bend(video,src,points,span*.205));
      video.updatePixels();
    }
  }
  push();translate(width-ox,oy);scale(-1,1);image(video,0,0,vw*k,vh*k);pop();
  $('status').textContent=valid?'':'Move your face into view';
  if(!valid){tracked=null;return null}
  const head=points[10],chin=points[152],l=points[33],r=points[263];
  const pose={x:width-ox-head.x*k,y:oy+k*(head.y-.17*(chin.y-head.y)),
    w:span*k*1.32,roll:clamp(-Math.atan2(r.y-l.y,r.x-l.x),-.6,.6),
    turn:clamp(((l.x+r.x)*.5-points[1].x)*3.6/Math.max(1,span),-1.22,1.22)};
  if(!tracked)tracked=pose;
  Object.keys(pose).forEach(key=>tracked[key]+=.32*(pose[key]-tracked[key]));
  return tracked;
}

// Standalone Chrome only. Nordic UART notifications are newline-separated hPa.
let peripheral,zero=null,buffer='',bleAt=0;
function feed(chunk){
  buffer+=chunk;
  const lines=buffer.split('\n');buffer=lines.pop().slice(-80);
  lines.forEach(line=>{
    const raw=Number(line);
    if(!line.trim()||!Number.isFinite(raw))return;
    if(zero===null)zero=raw;
    const p=raw-zero;
    bleAt=performance.now();
    if(Math.abs(p)<1)zero+=p*.01;
    if(p>=3&&!hold)press('ble',clamp(p/20,.38,1));
    if(hold?.source==='ble'){
      hold.strength=clamp(p/20,.28,1);
      hold.peak=Math.max(hold.peak,hold.strength);
      if(p<1.5)endPress('ble');
    }
  });
}
setInterval(()=>{if(hold?.source==='ble'&&performance.now()-bleAt>1200)endPress('ble')},300);
async function bluetooth(){
  unlock();
  const btn=$('device'),label=btn.querySelector('span');
  if(peripheral?.gatt.connected)return peripheral.gatt.disconnect();
  const nus='6e400001-b5a3-f393-e0a9-e50e24dcca9e';
  try{
    btn.disabled=true;label.textContent='Pairing…';
    peripheral=await navigator.bluetooth.requestDevice({filters:[{name:'Ppomo'},{services:[nus]}],optionalServices:[nus]});
    peripheral.addEventListener('gattserverdisconnected',()=>{
      endPress('ble');label.textContent='Connect';btn.classList.remove('on');
    });
    const server=await peripheral.gatt.connect();
    const service=await server.getPrimaryService(nus);
    const tx=await service.getCharacteristic(nus.replace('0001-','0003-'));
    zero=null;buffer='';
    tx.addEventListener('characteristicvaluechanged',e=>feed(new TextDecoder().decode(e.target.value)));
    await tx.startNotifications();
    label.textContent='Connected';btn.classList.add('on');
  }catch(e){
    if(peripheral?.gatt.connected)peripheral.gatt.disconnect();
    label.textContent='Connect';console.warn(e);
  }finally{btn.disabled=false}
}

// Paint the near ear over the back when its projected circle is inside
// the silhouette. Depth fades the far ear on rear views.
function ears(a,b){
  [-1,1].forEach(sign=>{
    const [x,y,d]=project(15*sign,30,39,a,b);
    const f=(N+Math.atan2(y*1.7,x)*N/TAU2)%N,i=f|0;
    const r=springs?ring[i].r+(ring[(i+1)%N].r-ring[i].r)*(f-i):1;
    const ctx=drawingContext;
    ctx.save();ctx.translate(x*r,y*r);
    const ft=(N+Math.atan2((y-8)*1.7,x)*N/TAU2)%N,j=ft|0;
    const rt=springs?ring[j].r+(ring[(j+1)%N].r-ring[j].r)*(ft-j):1;
    ctx.translate(x*(rt-r),y*(rt-r));
    ctx.scale(.93*rt,rt*.98);
    ctx.globalAlpha=clamp((d-8)/19);
    const g=ctx.createRadialGradient(-1,-4,.3,0,0,9);
    g.addColorStop(0,'#fffcf9');g.addColorStop(.25,'#ffeaf3');
    g.addColorStop(.79,'#ffd4e478');g.addColorStop(1,'#d484a400');
    const lip=new Path2D('M-6.5 2C-7 -12 6 -12 6.5 1 Q0 0 -6.5 2');
    ctx.fillStyle=g;ctx.fill(lip);
    const rim=ctx.createLinearGradient(0,-8,0,2);
    rim.addColorStop(0,'#fff9');rim.addColorStop(1,'#ffffff00');
    ctx.beginPath();ctx.moveTo(-6.5,2);ctx.bezierCurveTo(-7,-12,6,-12,6.5,1);
    ctx.strokeStyle=rim;ctx.lineWidth=.42;ctx.stroke();
    ctx.restore();
  });
}


const PPOMO_CSS = `
*{box-sizing:border-box}
:root{--ink:#392d4b;--plum:#7551b8;--milk:#ffffffa8}
body{height:100vh;margin:0;color:var(--ink);font:600 15px/1.35 "Trebuchet MS",Arial,sans-serif;overflow:hidden;user-select:none;background:radial-gradient(ellipse at 50% 47%,#fffbf6 0%,#fdf0f0 34%,transparent 70%),linear-gradient(165deg,#dedbff,#fbe3ec 62%,#ffebd8)}
canvas{display:block;touch-action:none;cursor:grab}
canvas:active{cursor:grabbing}
main{position:fixed;inset:0}
header,footer,nav,.row,button,.brand{display:flex;align-items:center;gap:10px}
header,footer{position:fixed;left:4vw;right:4vw;justify-content:space-between;pointer-events:none}
header{top:4vh}footer{bottom:5vh}
button,nav,.meter,.brand{pointer-events:auto}
button,nav,.meter{background:var(--milk);border:1px solid #ffffffeb;border-radius:32px;box-shadow:0 5px 16px #6e45600b}
button{color:inherit;font:inherit;padding:0 17px;height:44px;cursor:pointer;justify-content:center;white-space:nowrap;gap:7px;transition:background .16s, transform .16s}
button:hover{background:white;transform:translateY(-1px)}
button:active{transform:scale(.95)}
button:focus-visible{outline:3px solid #8e69dc}
button.on{background:var(--ink);color:white;border-color:transparent}
svg{width:21px;height:21px;stroke:currentColor;stroke-width:1.85;fill:none;stroke-linecap:round;stroke-linejoin:round}
.brand{letter-spacing:-2px;font:bold 33px/1 "Trebuchet MS",sans-serif;gap:9px}
.brand svg{width:45px;height:39px}
.small{width:44px;padding:0}
nav{padding:5px;gap:3px}nav button{background:none;border:none;box-shadow:none;height:40px}
.meter{padding:12px 20px;gap:14px;height:52px;font-size:14px}
#bar{background:#ded6e899;border-radius:12px;overflow:hidden;width:8vw;min-width:65px;height:10px}
#fill{height:100%;background:linear-gradient(90deg,#b596ec,#ff829e);width:0;border-radius:8px}
#amount{font-variant-numeric:tabular-nums;min-width:39px;text-align:right}
#count{color:var(--plum);font:bold 21px Arial}
#hint,#status{position:fixed;left:50%;transform:translateX(-50%);text-align:center;white-space:nowrap;pointer-events:none}
#hint{bottom:calc(5vh + 88px);font-size:14px;display:flex;align-items:center;gap:9px}
#status{top:calc(4vh + 62px);font-size:13px;color:#715c82;white-space:normal;width:90vw}
kbd{font:inherit;background:#fff9;box-shadow:0 2px 0 #dfceda;padding:4px 12px;border-radius:8px}
#squeeze{background:#7349bc;color:white;border:none;box-shadow:0 5px 0 #51358b;height:48px;padding:0 24px;touch-action:none}
#squeeze:active,#squeeze.held{transform:translateY(3px);box-shadow:0 2px 0 #51358b}
#dock{position:absolute;left:50%;transform:translateX(-50%)}
#status:empty{display:none}.live #hint,.live #status,.live .brand{background:#fffc;padding:7px 14px;border-radius:24px}
.live button:not(.on):not(#squeeze),.live nav,.live .meter{background:#fff}
[hidden]{display:none!important}
@media(max-width:970px){
footer{flex-wrap:wrap;justify-content:center;bottom:4vh}
#dock{position:static;transform:none;order:2;width:100%;justify-content:center}
#hint{bottom:calc(4vh + 128px)}
.meter{height:40px;padding:6px 15px}
nav button{height:34px;padding:0 13px}
#squeeze{height:42px}
}
@media(max-width:580px){
footer{flex-direction:column}body{font-size:13px}.row,header,footer{gap:6px}.brand{font-size:24px}.brand svg{width:33px}.small{width:36px}button{height:36px;padding:0 9px}
#hint{font-size:12px;gap:6px;bottom:calc(4vh + 160px)}#camera span,#device span,nav svg{display:none}
#squeeze{padding:0 15px}.meter{font-size:12px;gap:7px}
}
@media(max-height:500px){header{top:8px}footer{flex-direction:row;bottom:8px;flex-wrap:nowrap;justify-content:space-between}#hint{display:none}#dock{width:auto;order:0}.meter{padding:5px 10px;gap:5px}#status{top:48px}#bar,nav svg{display:none}}
@media(max-height:630px) and (min-height:501px){#hint{bottom:calc(4vh + 120px)}footer{flex-direction:row}#dock{order:2}#hint{font-size:12px}}
@media(max-width:580px) and (max-height:630px) and (min-height:501px){#hint{display:none}footer{flex-direction:column}}
@media(max-height:500px) and (max-width:650px){footer{gap:3px}.meter{font-size:12px;padding:5px 8px}#noun{display:none}nav button{padding:0 8px}#squeeze{padding:0 8px}#dock{gap:3px}}
`;
const PPOMO_UI = `
<header>
<div class="brand"><svg viewBox="0 0 46 38"><path fill="#fff5f5" stroke-width="2.6" d="M4 18Q2 2 12 5Q16 6 17 10Q23 9 29 10Q34 0 40 6Q44 9 42 18Q51 35 23 35Q-5 35 4 18Z"/><path stroke-width="3" d="M13 21v1m20-1v1"/><path d="M18 24q2 4 5 0q3 4 5 0"/></svg>Ppomo</div>
<div class="row">
<button id="device" hidden title="Connect Ppomo"><svg viewBox="0 0 24 24"><path d="m5 6 13 11-6 5V2l6 5L5 18"/></svg><span>Connect</span></button>
<button id="sound" class="small" aria-label="Toggle sound" title="Sound (M)"><svg viewBox="0 0 24 24"><path d="M3 9h4l5-5v16l-5-5H3Z"/><path id="waves" d="M16 8q3 4 0 8M19 5q6 7 0 14"/></svg></button>
<button id="camera" aria-label="Toggle camera" title="Camera (C)"><svg viewBox="0 0 24 24"><rect x="2" y="5" width="14" height="14" rx="4"/><path d="m16 10 6-4v12l-6-4"/></svg><span>Camera</span></button>
</div>
</header>
<div id="status" role="status"></div>
<div id="hint"><kbd>Space</kbd> or tap to squish <b>·</b> Drag to rotate</div>
<footer>
<nav aria-label="Simulation">
<button id="scaleMode" title="Scale (1)"><svg viewBox="0 0 24 24"><path d="M3 12h18M7 8l-4 4 4 4m10-8 4 4-4 4M8 4h8M8 20h8"/></svg>Scale</button>
<button id="springMode" class="on" title="Springs (2)"><svg viewBox="0 0 24 24"><path d="M2 12h3l2-8 4 16 4-16 3 8h4"/></svg>Springs</button>
</nav>
<div class="row" id="dock"><button id="squeeze">Squish!</button>
<button class="small" id="reset" aria-label="Reset" title="Reset (R)"><svg viewBox="0 0 24 24"><path d="M4 10a8 8 0 1 1 1 7M4 4v6h6"/></svg></button></div>
<div class="row meter"><b id="count">0</b> <span id="noun">squeezes</span> <div id="bar"><div id="fill"></div></div><span id="amount">0%</span></div>
</footer>
`;
const raySteps=Array.from({length:324},(_,i)=>81-i*.25);
const pixelIndices=Uint32Array.from({length:W*H},(_,i)=>i);
function visitRange(first,stop,visit){
  if(stop>first)pixelIndices.subarray(first,stop).forEach(visit);
}
