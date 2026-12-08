// Referencia de la tarea 1c: grabar voz en el navegador sin el procesamiento de "llamada".
// Tres piezas: (1) restricciones del micrófono, (2) captura con AudioWorklet, (3) WAV de 24 bits
// y alineación con la pista usando la latencia medida. Probado en Node (codificador y alineación).

// 1) Micrófono "tal como se canta": sin cancelación de eco, sin supresión de ruido, sin ganancia automática.
export const RESTRICCIONES_MIC = {
  audio: {
    echoCancellation: false,
    noiseSuppression: false,
    autoGainControl: false,
    channelCount: 1,
    // sin sampleRate: se usa la frecuencia nativa del micrófono, como recomiendan las buenas prácticas
  },
};

// 2) Procesador del AudioWorklet (va en un archivo aparte, p. ej. captura-worklet.js):
//    copia cada bloque de 128 muestras y lo manda al hilo principal. Nada de procesamiento aquí.
export const CODIGO_WORKLET = `
class Captura extends AudioWorkletProcessor {
  process(inputs) {
    const ch = inputs[0] && inputs[0][0];
    if (ch) this.port.postMessage(ch.slice(0));
    return true;
  }
}
registerProcessor('captura', Captura);
`;

// Medidor con aviso de recorte: pico del bloque en dBFS; recorte si alguna muestra llega a 0.999.
export function medir(bloque) {
  let pico = 0, recorte = false;
  for (const x of bloque) { const a = Math.abs(x); if (a > pico) pico = a; if (a >= 0.999) recorte = true; }
  return { picoDb: pico > 0 ? 20 * Math.log10(pico) : -Infinity, recorte };
}

// 3a) WAV PCM de 24 bits, mono, a la frecuencia nativa.
export function wav24(muestras, frecuencia) {
  const n = muestras.length, bytesDatos = n * 3;
  const buf = new ArrayBuffer(44 + bytesDatos), v = new DataView(buf);
  const txt = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
  txt(0, 'RIFF'); v.setUint32(4, 36 + bytesDatos, true); txt(8, 'WAVE');
  txt(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, frecuencia, true); v.setUint32(28, frecuencia * 3, true); v.setUint16(32, 3, true); v.setUint16(34, 24, true);
  txt(36, 'data'); v.setUint32(40, bytesDatos, true);
  let o = 44;
  for (let i = 0; i < n; i++) {
    const x = Math.max(-1, Math.min(1, muestras[i]));
    let e = Math.round(x < 0 ? x * 8388608 : x * 8388607);
    if (e < 0) e += 16777216;
    v.setUint8(o, e & 255); v.setUint8(o + 1, (e >> 8) & 255); v.setUint8(o + 2, (e >> 16) & 255); o += 3;
  }
  return new Uint8Array(buf);
}

// 3b) Latencia de ida y vuelta medida con un clic: se reproduce un clic y se busca dónde llega a la grabación.
//     Con audífonos no hay retorno acústico: la medición se hace una vez por micrófono acercando el
//     audífono al micrófono, y se guarda como "compensación de este micrófono".
export function medirLatencia(grabacion, frecuencia, inicioClicMuestras, umbral = 0.3) {
  for (let i = inicioClicMuestras; i < grabacion.length; i++) {
    if (Math.abs(grabacion[i]) >= umbral) return (i - inicioClicMuestras) / frecuencia;
  }
  return null;
}

// Alinear la toma con la pista: se descartan las primeras muestras correspondientes a la latencia.
export function alinear(muestras, frecuencia, latenciaS) {
  const quitar = Math.max(0, Math.round(latenciaS * frecuencia));
  return muestras.subarray ? muestras.subarray(quitar) : muestras.slice(quitar);
}
