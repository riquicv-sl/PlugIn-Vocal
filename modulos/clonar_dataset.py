"""Referencia de CLONAR: revisión y corte del material de entrenamiento de una voz.
Aplica las reglas de las guías públicas (RVC, ElevenLabs): voz sola, seca, sin ruido,
nivel constante, sin silencios largos, duración suficiente. Ejecutar: python3 clonar_dataset.py
"""
import numpy as np

SR = 48000


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def cortar_por_silencios(x, sr=SR, umbral_db=-45, min_silencio_s=0.4, largo_min_s=1.0, largo_max_s=10.0):
    """Corta en los silencios (como el preprocesado de RVC) y descarta trozos de menos de 1 s.
    Los trozos largos se parten en piezas de hasta 10 s."""
    ventana = int(0.02 * sr)
    n = len(x) // ventana
    niveles = np.array([rms_db(x[i * ventana:(i + 1) * ventana]) for i in range(n)])
    voz = niveles > umbral_db
    trozos, inicio, silencio = [], None, 0
    min_sil = int(min_silencio_s / 0.02)
    for i, v in enumerate(voz):
        if v:
            if inicio is None:
                inicio = i
            silencio = 0
        elif inicio is not None:
            silencio += 1
            if silencio >= min_sil:
                trozos.append((inicio, i - silencio + 1)); inicio = None; silencio = 0
    if inicio is not None:
        trozos.append((inicio, n))
    salida = []
    for a, b in trozos:
        seg = x[a * ventana:b * ventana]
        paso = int(largo_max_s * sr)
        for k in range(0, len(seg), paso):
            pieza = seg[k:k + paso]
            if len(pieza) >= largo_min_s * sr:
                salida.append(pieza)
    return salida


def revisar(x, sr=SR):
    """Problemas que arruinan un clon: recorte, ruido de fondo alto, nivel desparejo, frecuencia de muestreo baja."""
    problemas = []
    if sr < 44100:
        problemas.append("frecuencia de muestreo menor a 44.1 kHz")
    if np.mean(np.abs(x) >= 0.999) > 0.0005:
        problemas.append("recorte (clipping)")
    ventana = int(0.05 * sr)
    if len(x) < 2 * sr:
        return problemas + ["audio demasiado corto para revisar (menos de 2 s)"]
    niveles = np.array([rms_db(x[i:i + ventana]) for i in range(0, len(x) - ventana, ventana)])
    piso = np.percentile(niveles, 5)   # el 5% más silencioso = piso de ruido
    voz = np.percentile(niveles, 90)
    if piso > -55:
        problemas.append(f"ruido de fondo alto ({piso:.0f} dBFS)")
    if voz - piso < 30:
        problemas.append(f"poca separación voz-ruido ({voz - piso:.0f} dB)")
    return problemas


def informe(clips, sr=SR, minutos_min=10, minutos_ideal=30):
    total_min = sum(len(c) for c in clips) / sr / 60
    nivel = [rms_db(c) for c in clips]
    out = {"minutos": round(total_min, 1), "clips": len(clips),
           "dispersion_nivel_db": round(float(np.std(nivel)), 1) if nivel else 0.0, "avisos": []}
    if total_min < minutos_min:
        out["avisos"].append(f"faltan minutos: hay {total_min:.1f}, mínimo {minutos_min} (ideal {minutos_ideal} o más)")
    if out["dispersion_nivel_db"] > 6:
        out["avisos"].append("nivel desparejo entre clips: normalizar o regrabar")
    return out


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    t = np.arange(int(3 * SR)) / SR
    frase = 0.3 * np.sin(2 * np.pi * 220 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
    silencio = np.zeros(int(0.8 * SR))
    toma = np.concatenate([frase, silencio, frase[:int(0.5 * SR)], silencio, np.tile(frase, 5)])
    toma = toma + rng.normal(0, 10 ** (-80 / 20), size=toma.shape)
    ok = 0
    clips = cortar_por_silencios(toma)
    assert len(clips) == 3, len(clips); ok += 1                         # frase, (0.5 s descartado), 15 s -> 10 + 5
    assert all(SR <= len(c) <= 10 * SR for c in clips); ok += 1
    assert revisar(toma) == [], revisar(toma); ok += 1                  # toma limpia: sin problemas
    ruidosa = toma + rng.normal(0, 10 ** (-40 / 20), size=toma.shape)
    assert any("ruido" in p for p in revisar(ruidosa)); ok += 1
    recortada = np.clip(toma * 6, -1, 1)
    assert any("recorte" in p for p in revisar(recortada)); ok += 1
    assert any("faltan minutos" in a for a in informe(clips)["avisos"]); ok += 1
    assert any("corto" in p for p in revisar(toma[:SR])); ok += 1
    print(f"{ok} pruebas OK")
