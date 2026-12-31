// All audio stays on this origin. A user gesture is required to start playback.
const root = document.querySelector('.listen');
const find = selector => root.querySelector(selector);
const audio = find('audio');
const tracks = JSON.parse(find('#tracks').textContent);
const play = find('.play');
const seek = find('.timeline input');
const canvas = find('canvas');
const pen = canvas.getContext('2d');
const places = [...root.querySelectorAll('[data-track]')];
const zh = document.documentElement.lang.startsWith('zh');
const langLink = document.querySelector('.lang');
const params = new URLSearchParams(location.search);
let index = Math.max(0, tracks.findIndex(t => t.id === params.get('scene')));
let offset = Math.max(0, Math.min(Number(params.get('at')) || 0, tracks[index].duration));
let serial = 0;

function stamp(value) {
  return '0:' + String(Math.floor(value)).padStart(2, '0');
}
function drawWave(ratio) {
  const values = tracks[index].wave;
  const width = canvas.clientWidth;
  if (!width || !pen) return;
  const height = canvas.clientHeight;
  const bars = Math.min(values.length, Math.max(1, Math.floor(width / 4)));
  const step = width / bars;
  pen.setTransform(canvas.width/width, 0, 0, canvas.height/height, 0, 0);
  pen.clearRect(0, 0, width, height);
  for (let i=0; i<bars; i++) {
    const amplitude = values[Math.floor(i/bars * values.length)] / 100;
    const length = 3 + (height-4) * Math.pow(amplitude, .76);
    pen.fillStyle = i/bars <= ratio ? '#ff925d' : 'rgba(255,255,255,.84)';
    pen.fillRect(i*step, (height-length)/2, step*.55, length);
  }
}
function progress(seconds) {
  seek.value = seconds;
  seek.setAttribute('aria-valuetext', stamp(seconds) + ' / ' + stamp(tracks[index].duration));
  find('#time').textContent = stamp(seconds);
  drawWave(seconds/tracks[index].duration);
}
function updatePlay() {
  play.classList.toggle('playing', !audio.paused);
  play.setAttribute('aria-label', audio.paused ? (zh?'播放':'Play') : (zh?'暂停':'Pause'));
}
function fallback() {
  find('.fallback').hidden = false;
  find('.fallback p').textContent = zh ? '播放器无法启动，可以直接打开声音文件。' : 'Playback unavailable. Open a sound directly.';
}
async function start() {
  const current = serial;
  try {
    await audio.play();
  } catch (error) {
    if (current === serial && error.name !== 'AbortError') fallback();
  }
}
function select(next, resume = false, seconds = 0) {
  serial++;
  index = (next + tracks.length) % tracks.length;
  const track = tracks[index];
  audio.pause();
  audio.src = track.src;
  offset = seconds;
  if (offset > 0) audio.preload = 'metadata';
  find('.scene').src = '/assets/scenes/' + track.id + '.webp';
  find('#number').textContent = '0' + (index+1);
  find('#track-name').textContent = track.place;
  find('#duration').textContent = stamp(track.duration);
  if (places.length) {
    find('#place').textContent = track.place;
    find('#sound-title').textContent = track.title;
    places.forEach((button, i) => button.setAttribute('aria-pressed', String(i===index)));
  }
  seek.max = track.duration;
  progress(seconds);
  updatePlay();
  if (resume) start();
}
audio.addEventListener('loadedmetadata', () => {
  if (offset) audio.currentTime = offset;
  offset = 0;
});
audio.addEventListener('timeupdate', () => progress(offset || audio.currentTime));
audio.addEventListener('play', updatePlay);
audio.addEventListener('pause', updatePlay);
audio.addEventListener('error', fallback);
audio.addEventListener('ended', () => {
  if (index < tracks.length-1) select(index+1, true);
});
play.addEventListener('click', () => audio.paused ? start() : audio.pause());
find('#prev').addEventListener('click', () => select(index-1, !audio.paused));
find('#next').addEventListener('click', () => select(index+1, !audio.paused));
places.forEach((button,i) => button.addEventListener('click', () => {
  if (i !== index) select(i, !audio.paused);
}));
seek.addEventListener('input', () => {
  const next = seek.valueAsNumber;
  if (audio.readyState) audio.currentTime = next;
  else {
    offset = next;
    audio.preload = 'metadata';
  }
  progress(next);
});
langLink.addEventListener('click', () => {
  const query = new URLSearchParams(langLink.search);
  query.set('scene', tracks[index].id);
  query.set('at', seek.value);
  langLink.search = query.toString();
});
window.addEventListener('pagehide', () => audio.pause());
find('.deck').hidden = false;
find('.places').hidden = !places.length;
find('.fallback').hidden = true;
select(index, false, offset);
new ResizeObserver(() => progress(offset || audio.currentTime)).observe(canvas);
