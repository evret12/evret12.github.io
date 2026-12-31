// Orthographic illustrations. Heights are analytic functions, not measured data.
(() => {
  const { sin, cos, exp, PI } = Math;
  const hill = (x, y, width) => exp(-(x * x + y * y) / width);
  const figures = [
    {
      title: 'Energy landscape',
      scale: .94,
      center: 236,
      angle: .57,
      height: (x, y) =>
        181 * hill(x - .16, y + .34, .16) +
        112 * hill(x + .55, y - .27, .14) +
        82 * hill(x - .65, y - .54, .12) -
        73 * hill(x - .02, y - .35, .15) +
        16 * sin(4 * x - 2 * y) * cos(4 * y + .5)
    },
    {
      title: 'Wave interference',
      scale: .8,
      center: 227,
      angle: .82,
      height: (x, y) => 42 + 51 * sin(6 * x + 2 * y) + 46 * cos(6 * y - x)
    },
    {
      title: 'Radial basis',
      scale: 1,
      center: 248,
      angle: .46,
      height(x, y) {
        const r = 11 * Math.hypot(x, y);
        return 20 + 202 * (r ? sin(r) / r : 1);
      }
    }
  ];

  const canvas = document.querySelector('.plot canvas');
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  ctx.scale(2, 2);
  ctx.lineJoin = 'round';
  let current = 0;
  let angle = figures[0].angle;

  function line(x, y, x2, y2) {
    ctx.moveTo(x, y);
    ctx.lineTo(x2, y2);
  }

  function backdrop() {
    ctx.fillStyle = '#69958c66';
    for (let y = 13; y < 380; y += 16) {
      for (let x = 10; x < 660; x += 16) ctx.fillRect(x, y, 1.3, 1.3);
    }
    ctx.beginPath();
    for (const x of [10, 650]) {
      for (const y of [13, 365]) {
        line(x - 5, y, x + 5, y);
        line(x, y - 5, x, y + 5);
      }
    }
    ctx.strokeStyle = '#6d958e';
    ctx.lineWidth = 1;
    ctx.stroke();
  }

  const compact = matchMedia('(max-width: 600px)');
  function render(resolution = compact.matches ? 70 : 100) {
    ctx.clearRect(0, 0, 660, 380);
    backdrop();

    // Keep both grid directions facing forward so strips can be painted back to front.
    const quarter = PI / 2;
    const turns = Math.floor(angle / quarter);
    const a = angle - turns * quarter;
    const c = cos(a), s = sin(a);
    const u = Math.round(cos(turns * quarter)), v = Math.round(sin(turns * quarter));
    const { height, center, scale } = figures[current];
    const step = 2 / resolution;
    const row = new Float32Array(resolution + 1);
    const prev = new Float32Array(resolution + 1);
    const xPos = i => 330 + 216 * ((i * step - 1) * c - y * s);
    const dx = 216 * step * s;
    let y;

    const paper = ctx.createLinearGradient(0, 40, 0, 360);
    paper.addColorStop(0, '#f9faf4');
    paper.addColorStop(.52, '#e3f2e9');
    paper.addColorStop(1, '#f6f9f2');
    for (let j = 0; j <= resolution; j++) {
      y = j * step - 1;
      for (let i = 0; i <= resolution; i++) {
        const x = i * step - 1;
        row[i] = center + scale * (88 * (x * s + y * c) - height(x * u + y * v, y * u - x * v));
      }
      if (j > 0) {
        ctx.beginPath();
        for (let i = 0; i <= resolution; i++) ctx.lineTo(xPos(i), row[i]);
        for (let i = resolution; i >= 0; i--) ctx.lineTo(xPos(i) + dx, prev[i]);
        ctx.closePath();
        ctx.fillStyle = paper;
        ctx.fill();

        ctx.beginPath();
        for (let i = 0; i <= resolution; i += 2) {
          line(xPos(i), row[i], xPos(i) + dx, prev[i]);
        }
        ctx.lineWidth = compact.matches ? 1 : .73;
        ctx.strokeStyle = '#197466b3';
        ctx.stroke();
      }
      ctx.beginPath();
      for (let i = 0; i <= resolution; i++) ctx.lineTo(xPos(i), row[i]);
      ctx.strokeStyle = '#06584f';
      ctx.lineWidth = j % 10 === 0 ? 1.36 : compact.matches ? 1.2 : .94;
      ctx.stroke();
      prev.set(row);
    }
  }

  const controls = document.querySelector('.controls');
  compact.addEventListener('change', () => render());
  canvas.title = 'Drag or use the arrow keys to rotate';
  canvas.addEventListener('keydown', event => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    angle += event.key === 'ArrowLeft' ? -.1 : .1;
    render();
  });
  function select(offset) {
    current = (current + offset + figures.length) % figures.length;
    angle = figures[current].angle;
    render();
    document.querySelector('.figure-id').textContent = 'Fig. 0' + (current + 1);
    document.querySelector('#figure-title').textContent = figures[current].title;
  }
  controls.firstElementChild.addEventListener('click', () => select(-1));
  controls.lastElementChild.addEventListener('click', () => select(1));

  let origin, frame;
  canvas.addEventListener('pointerdown', event => {
    if (!event.isPrimary || event.button !== 0) return;
    origin = angle - event.clientX * .009;
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove', event => {
    if (!canvas.hasPointerCapture(event.pointerId)) return;
    angle = origin + event.clientX * .009;
    if (!frame) frame = requestAnimationFrame(() => {
      render(64);
      frame = null;
    });
  });
  canvas.addEventListener('lostpointercapture', () => {
    cancelAnimationFrame(frame);
    frame = null;
    render();
  });

  render();
  document.querySelector('#fallback').hidden = true;
  controls.hidden = canvas.hidden = false;
})();
