import {init, start, fullscreen} from './lib/hl-engine.js';

const form = document.querySelector('form');
const canvas = document.querySelector('canvas');
const play = document.querySelector('#play');
const full = document.querySelector('#full');
const status = document.querySelector('output');
const upload = document.querySelector('#upload');
const input = upload.querySelector('input');
const url = 'data/valve.zip';
let ready = false;
let remote = false;
let started = false;

function update() {
  play.disabled = !ready || !(remote || input.files.length);
  if (ready) status.textContent = remote ? 'CD-Daten gefunden.' : 'Importiere die CD oder wähle das Spielarchiv.';
}

function fail(error) {
  console.error(error);
  form.hidden = false;
  status.textContent = `${error} · Zum Neustart die Seite neu laden.`;
}

input.onchange = update;
full.onclick = () => fullscreen();
canvas.onclick = () => {
  canvas.focus();
  if (started && !document.pointerLockElement) canvas.requestPointerLock();
};
// Legacy Emscripten calls this optional launcher hook on shutdown.
window.showElement = () => fail('Engine beendet');
window.Module.TOTAL_MEMORY = 256 * 1024 * 1024;
init({canvas, location: 'lib', setStatus(text) {
  if (text === 'Scripts downloaded!') {
    ready = true;
    update();
  } else if (text.startsWith('Exception')) fail(text);
}});
fetch(url, {method: 'HEAD'}).then(response => {
  remote = response.ok;
}).catch(() => {}).finally(() => {
  upload.hidden = remote;
  update();
});

form.onsubmit = async event => {
  event.preventDefault();
  play.disabled = true;
  status.textContent = 'Spieldaten werden geladen …';
  try {
    const source = remote ? await fetch(url) : input.files[0];
    if (source.ok === false) throw Error(`HTTP ${source.status}`);
    const zip = await source.arrayBuffer();
    if (new DataView(zip).getUint32(0, true) !== 0x04034b50) throw Error('Kein ZIP-Archiv');
    form.hidden = true;
    canvas.focus();
    started = true;
    start({zip, filesystem: 'RAM', map: document.querySelector('#map').value,
      args: ['-width', '960', '-height', '540', '-windowed', '-console']});
    full.disabled = false;
  } catch (error) { fail(error); }
};
