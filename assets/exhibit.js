// Small visual explanations, independent of the original experiments and datasets.
(() => {
  const demo = document.querySelector('#demo');
  const slider = demo.querySelector('input');
  const output = demo.querySelector('output');
  const ctx = demo.querySelector('canvas').getContext('2d');
  if (!ctx) return;
  const zh = document.documentElement.lang === 'zh-CN';
  const { sin, cos, PI, abs } = Math;
  const blue = '#789bff', ivory = '#f8faff', orange = '#ff995e';
  ctx.scale(2, 2);

  function line(x,y,a,b,ink,width=1) {
    ctx.strokeStyle = ink;
    ctx.lineWidth = width;
    ctx.beginPath();
    ctx.moveTo(x,y);
    ctx.lineTo(a,b);
    ctx.stroke();
  }
  function point(x,y,r,ink,outline=false) {
    ctx.fillStyle = ctx.strokeStyle = ink;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(x,y,r,0,2*PI);
    if (outline) ctx.stroke();
    else ctx.fill();
  }
  function grid() {
    for (let x=40; x<=680; x+=40) line(x,26,x,234,'#303750');
    for (let y=50; y<=210; y+=40) line(40,y,680,y,'#303750');
  }
  function humloom(value) {
    grid();
    [66,137,211,253,312,344,421,456,508,548,590,657].forEach((x,i)=>{
      const y = 50 + (i*3%5)*40;
      const position = x + (40*Math.round(x/40)-x)*value/100;
      point(x,y,10,'#8492b7',true);
      line(x,y,position,y,blue,3);
      point(position,y,7,i%2 ? orange : blue);
    });
    return value+'%';
  }
  // Deterministic samples from a bowl, coils and two thin rods.
  let bowl;
  function samples() {
    const points = [];
    for (let i=1;i<11500;i++) {
      const t=i*2.399963, r=(i%89)/89;
      const radius = 63+92*Math.sqrt(r);
      points.push([radius*cos(t),radius*sin(t),77-105*r,r>.96 ? ivory : blue]);
      if(i%2) {
        const k=(24+98*r)+12*sin(7*t);
        points.push([k*cos(t),k*sin(t),-58+22*r+10*sin(12*t),orange]);
      }
      if(i<1500) points.push([r*192-40,8+29*(i%2)+4*sin(t),-48-63*r+5*cos(t),ivory]);
    }
    return points;
  }
  function splats(value) {
    bowl ??= samples();
    const a=value*PI/180, c=cos(a), s=sin(a);
    const bins=Array.from({length:64},()=>[]);
    for(const [x,z,y,ink] of bowl) {
      const d=x*s+z*c;
      const bucket=Math.max(0,Math.min(63,Math.floor(32+(d-y*.38)/6)));
      bins[bucket].push([360+x*c-z*s,145+d*.38+y*.87,ink]);
    }
    for (const bin of bins) {
      for (const [x,y,ink] of bin) {
        ctx.fillStyle=ink;
        ctx.fillRect(x,y,2.2,2.2);
      }
    }
    return value+'°';
  }
  function airflow(value) {
    const misses = value ? [1,2,5,11,17] : [3,14];
    const dir = value ? [0,1] : [1,0];
    for(let i=0;i<3;i++) {
      const x=60+i*35*dir[1], y=85+i*35*dir[0];
      const a=x+68*dir[0], b=y+68*dir[1];
      line(x,y,a,b,blue,4);
      for(let side of [-1,1]) line(a,b,a-13*dir[0]+side*10*dir[1],b-13*dir[1]+side*10*dir[0],blue,4);
    }
    for(let i=0;i<18;i++) {
      const miss=misses.includes(i);
      point(208+86*(i%6),58+72*Math.floor(i/6),23,miss?orange:'#80efcc',miss);
    }
    return (value ? (zh?'沿栏杆':'Along') : (zh?'垂直栏杆':'Across'))+' · '+(18-misses.length)+' / 18';
  }
  function scoring(value) {
    grid();
    const x=t=>620-44*abs(t-12), y=t=>53+t*7;
    line(635,82,635,181,ivory,14);
    for (let i=0;i<=20;i++) point(x(i),y(i),3,'#7b8aaa');
    line(x(value),y(value),620,y(value),orange,2);
    point(x(value),y(value),9,blue);
    point(620,137,10,orange,true);
    return value+' · '+(zh?'横向距离 ':'Gap ')+(620-x(value));
  }
  function pendulum(value) {
    grid();
    for(const [k,ink] of [[1,ivory],[1+value/100,orange]]) {
      const y=x=>130+76*cos(x/640*10*PI*k);
      for(let i=0;i<640;i++) line(40+i,y(i),41+i,y(i+1),ink,3);
    }
    return '+'+value+'%';
  }
  const draw = { humloom, splats, airflow, scoring, pendulum }[demo.dataset.kind];
  function render() {
    ctx.clearRect(0,0,720,260);
    output.textContent = draw(slider.valueAsNumber);
    slider.setAttribute('aria-valuetext',output.textContent);
  }
  slider.addEventListener('input',render);
  render();
  demo.hidden=false;
})();
