import { wav24, medir, medirLatencia, alinear, RESTRICCIONES_MIC } from './grabar.mjs';
let ok = 0;
const sr = 48000;
const x = new Float32Array(sr / 10).map((_, i) => 0.5 * Math.sin(2 * Math.PI * 440 * i / sr));
const w = wav24(x, sr);
const dv = new DataView(w.buffer);
const txt = (o, n) => String.fromCharCode(...w.slice(o, o + n));
if (txt(0, 4) === 'RIFF' && txt(8, 4) === 'WAVE' && dv.getUint16(34, true) === 24 && dv.getUint32(24, true) === sr) ok++;
if (w.length === 44 + x.length * 3) ok++;
// Ida y vuelta: decodificar una muestra de 24 bits y comparar
const dec = i => { let e = w[44 + i * 3] | (w[45 + i * 3] << 8) | (w[46 + i * 3] << 16); if (e & 0x800000) e -= 0x1000000; return e / 8388608; };
let maxErr = 0; for (let i = 0; i < x.length; i++) maxErr = Math.max(maxErr, Math.abs(dec(i) - x[i]));
if (maxErr < 1e-6) ok++;
// Recorte detectado y extremos sin desbordar
if (medir(new Float32Array([0.2, -1.0])).recorte && !medir(new Float32Array([0.2, 0.5])).recorte) ok++;
const ext = wav24(new Float32Array([1.5, -1.5]), sr); if (ext.length === 50) ok++;
// Latencia: clic que llega 12 ms tarde
const g = new Float32Array(sr); const ini = 1000; g[ini + Math.round(0.012 * sr)] = 0.8;
const lat = medirLatencia(g, sr, ini); if (Math.abs(lat - 0.012) < 1 / sr) ok++;
// Alineación descarta exactamente esas muestras
if (alinear(new Float32Array(sr), sr, 0.012).length === sr - 576) ok++;
// El micrófono se pide sin procesamiento
const a = RESTRICCIONES_MIC.audio; if (!a.echoCancellation && !a.noiseSuppression && !a.autoGainControl) ok++;
console.log(`${ok} pruebas OK`);
process.exit(ok === 8 ? 0 : 1);
