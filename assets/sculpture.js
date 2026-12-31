// Parametric tubes sampled as a blue point cloud. Only redraw on interaction.
(() => {
  const canvas = document.querySelector('#cloud');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const { sin, cos, PI, hypot, pow } = Math;
  const tau = 2 * PI;
  const count = 92000;
  const curves = [
    t => [sin(t) + 2*sin(2*t), cos(t) - 2*cos(2*t), -1.13*sin(3*t)],
    t => [(2 + cos(2*t))*cos(3*t), (2 + cos(2*t))*sin(3*t), sin(4*t)],
    t => [2.52*cos(t), 2.52*sin(t), 1.68*sin(3*t)]
  ];
  let which = 0, azimuth, elevation, points, zoom, panX, panY;
  let seed;
  function noise() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  function build() {
    seed = 1031;
    const curve = curves[which];
    points = new Float32Array(count*6);
    for (let i=0; i<points.length; i+=6) {
      const t = noise()*tau;
      const [x,y,z] = curve(t);
      const [a,b,c] = curve(t+.001);
      const length = hypot(a-x,b-y,c-z);
      const dx = (a-x)/length, dy = (b-y)/length, dz = (c-z)/length;
      const flat = hypot(dx,dy);
      const spin = noise()*tau;
      const k = sin(spin)/flat, h = cos(spin)/flat;
      const nx = -dy*h - dx*dz*k, ny = dx*h - dy*dz*k, nz = flat*flat*k;
      const spread = noise();
      const r = [.643,.55,.83][which]*(1 + .085*cos(3*t) + .018*sin(spin*19+t*7)
        + pow(spread,8)*noise()*.89 - noise()*.06);
      points.set([x+nx*r,y+ny*r,z+nz*r,nx,ny,nz], i);
    }
    azimuth = [-.07,.23,.46][which];
    elevation = [.19,.44,.76][which];
    fit();
  }
  const ca=cos(-.31), sa=sin(-.31);
  function fit() {
    let minX=10,maxX=-10,minY=10,maxY=-10;
    const a=cos(azimuth),b=sin(azimuth),c=cos(elevation),d=sin(elevation);
    for(let i=0; i<points.length; i+=6) {
      const x=points[i]*a+points[i+2]*b;
      const y=points[i+1]*c+(points[i]*b-points[i+2]*a)*d;
      const rx=x*ca-y*sa, ry=x*sa+y*ca;
      minX=Math.min(rx,minX); maxX=Math.max(rx,maxX);
      minY=Math.min(ry,minY); maxY=Math.max(ry,maxY);
    }
    zoom=Math.min(534/(maxX-minX),478/(maxY-minY));
    panX=-(minX+maxX)/2; panY=-(minY+maxY)/2;
  }
  const palette = Array.from({length:64}, (_,i) => {
    const t=i/63;
    return 'rgb('+Math.round(6+53*t*t)+','+Math.round(19+98*t)+','+Math.round(106+149*Math.min(1,t*1.75))+')';
  });
  const buckets = Array.from({length:64},()=>[]);
  function draw(fast=false) {
    for (const group of buckets) group.length=0;
    const a=cos(azimuth),b=sin(azimuth),c=cos(elevation),d=sin(elevation);
    ctx.clearRect(0,0,740,484);
    for(let i=0; i<points.length; i+=fast?18:6) {
      const x=points[i]*a+points[i+2]*b;
      const z=points[i+2]*a-points[i]*b;
      const y=points[i+1]*c-z*d;
      const depth=points[i+1]*d+z*c;
      const nx=points[i+3]*a+points[i+5]*b;
      const nz=points[i+5]*a-points[i+3]*b;
      const ny=points[i+4]*c-nz*d;
      const lit=.4-.24*nx-.42*ny+.14*depth;
      const size=(fast?2.7:2.04) + .14*depth + .32*sin(i);
      const X=(x*ca-y*sa+panX)*zoom*1.36, Y=(x*sa+y*ca+panY)*zoom;
      const j=Math.min(63,Math.max(0,Math.floor(depth*7+32)));
      buckets[j].push(370+X,242+Y,size,Math.max(0,Math.min(63,Math.floor(63*lit))));
    }
    ctx.globalAlpha=.84;
    for(const group of buckets) {
      for(let i=0;i<group.length;i+=4) {
        ctx.fillStyle=palette[group[i+3]];
        ctx.fillRect(group[i],group[i+1],group[i+2],group[i+2]);
      }
    }
  }
  ctx.scale(2,2);
  let drag, frame;
  canvas.addEventListener('pointerdown', e => {
    if (e.button!==0 || !e.isPrimary) return;
    canvas.setPointerCapture(e.pointerId);
    drag=[e.clientX,e.clientY,azimuth,elevation];
  });
  canvas.addEventListener('pointermove',e=>{
    if (!drag || !canvas.hasPointerCapture(e.pointerId)) return;
    azimuth=drag[2]+(e.clientX-drag[0])*.009;
    elevation=drag[3]-(e.clientY-drag[1])*.009;
    if(!frame) frame=requestAnimationFrame(()=>{fit();draw(true);frame=null;});
  });
  canvas.addEventListener('lostpointercapture',()=>{
    cancelAnimationFrame(frame); frame=drag=null; fit(); draw();
  });
  canvas.addEventListener('keydown', e=>{
    if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)) return;
    e.preventDefault();
    azimuth+=(Number(e.key==='ArrowRight')-Number(e.key==='ArrowLeft'))*.16;
    elevation+=(Number(e.key==='ArrowDown')-Number(e.key==='ArrowUp'))*.16;
    fit();draw();
  });
  const change=document.querySelector('#reshape');
  change.addEventListener('click',()=>{
    which=(which+1)%curves.length;
    build(); draw();
    document.querySelector('#shape').textContent='0'+(which+1);
  });
  build();draw();
  document.querySelector('#still').hidden=true;
  canvas.hidden=change.hidden=false;
})();
