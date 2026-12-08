"""Referencia de la tarea 1b de AFINAR: modo simple (Nivel y Suavidad), curva por puntos de control,
operaciones por nota (mover, estirar, vibrato) y detección de tonalidad con desvío respecto de La 440.
Sin dependencias fuera de numpy. Ejecutar: python3 afinar_editor.py
"""
import numpy as np

# ---------- 1. Modo simple: dos controles que mueven los detallados ----------
def modo_simple(nivel, suavidad):
    """nivel 0..1 = qué tan fuerte encaja la nota; suavidad 0..1 = cuánto se conserva lo natural.
    Devuelve los parámetros detallados de AFINAR (mismos nombres que afinar.md)."""
    nivel = float(np.clip(nivel, 0, 1)); suavidad = float(np.clip(suavidad, 0, 1))
    return {
        "proporcion_pct": round(100 * nivel, 1),                       # cuánto de la corrección se aplica
        "velocidad_ms": round(0.1 + 400 * (1 - nivel) ** 2, 1),        # nivel 1 = casi instantáneo (efecto)
        "flex_cents": round(50 * (1 - nivel), 1),                      # tolerancia antes de corregir
        "transicion_ms": round(20 + 200 * suavidad, 1),                # glissandos naturales
        "humanizar_pct": round(100 * suavidad, 1),
        "vibrato_natural_pct": round(100 * suavidad, 1),               # 100 = se conserva intacto
    }


# ---------- 2. Curva por puntos de control (doble clic en una nota) ----------
def curva_por_puntos(t, puntos):
    """Interpolación cúbica monótona (Fritsch-Carlson, PCHIP): pasa por cada punto y no 'se pasa' entre
    puntos que suben o bajan, así no aparecen picos que el usuario no dibujó.
    t: tiempos donde evaluar. puntos: [(tiempo, cents)] ordenados."""
    x = np.array([p[0] for p in puntos], float); y = np.array([p[1] for p in puntos], float)
    if len(x) == 1:
        return np.full_like(np.asarray(t, float), y[0])
    h = np.diff(x); d = np.diff(y) / h
    m = np.zeros_like(y)
    m[0], m[-1] = d[0], d[-1]
    for k in range(1, len(x) - 1):
        if d[k - 1] * d[k] <= 0:
            m[k] = 0.0
        else:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    t = np.clip(np.asarray(t, float), x[0], x[-1])
    i = np.clip(np.searchsorted(x, t, side="right") - 1, 0, len(x) - 2)
    s = (t - x[i]) / h[i]
    h00, h10 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s
    h01, h11 = -2 * s**3 + 3 * s**2, s**3 - s**2
    return h00 * y[i] + h10 * h[i] * m[i] + h01 * y[i + 1] + h11 * h[i] * m[i + 1]


# ---------- 3. Operaciones por nota ----------
def _velocidad_vibrato(f0, fps):
    """Velocidad del vibrato (3 a 9 Hz) por el pico del espectro de la oscilación; None si no hay."""
    x = f0 - np.mean(f0)
    if len(x) < fps // 2:
        return None
    esp = np.abs(np.fft.rfft(x * np.hanning(len(x)), n=4096))
    fr = np.fft.rfftfreq(4096, 1 / fps)
    banda = (fr >= 3) & (fr <= 9)
    return float(fr[banda][np.argmax(esp[banda])]) if esp[banda].max() > 0 else None


def escalar_vibrato(f0_cents, factor, fps=100):
    """factor 0 = quita el vibrato, 1 = igual, 2 = lo duplica.
    La tendencia se saca con un promedio sobre DOS PERÍODOS COMPLETOS del vibrato medido, que es lo que lo
    cancela; con una ventana fija quedan restos (error corregido en la primera versión de esta referencia)."""
    f0 = np.asarray(f0_cents, float)
    vel = _velocidad_vibrato(f0, fps)
    n = int(round(2 * fps / vel)) if vel else int(0.25 * fps)
    n = max(3, n)
    pad = np.pad(f0, (n // 2, n - 1 - n // 2), mode="edge")
    tendencia = np.convolve(pad, np.ones(n) / n, mode="valid")
    return tendencia + factor * (f0 - tendencia)


def mover_nota(inicio_s, fin_s, desplazamiento_s, min_s=0.0):
    """Corre una nota en el tiempo sin dejarla antes del inicio permitido."""
    d = max(desplazamiento_s, min_s - inicio_s)
    return inicio_s + d, fin_s + d


def estirar_nota(inicio_s, fin_s, factor, min_dur_s=0.03):
    """Estira o acorta desde el inicio de la nota; nunca por debajo de 30 ms."""
    return inicio_s, inicio_s + max(min_dur_s, (fin_s - inicio_s) * factor)


# ---------- 4. Tonalidad y desvío respecto de La 440 ----------
MAYOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])   # Krumhansl-Kessler
MENOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
NOMBRES = ["Do", "Do#", "Re", "Re#", "Mi", "Fa", "Fa#", "Sol", "Sol#", "La", "La#", "Si"]


def desvio_afinacion(f0_cents):
    """Desvío global en cents respecto del temperado con La 440 (media circular de las desviaciones).
    Devuelve (cents, La de referencia en Hz)."""
    c = np.asarray([x for x in f0_cents if x is not None and np.isfinite(x)], float)
    dev = c - 100 * np.round(c / 100)
    ang = 2 * np.pi * dev / 100
    off = 100 * np.angle(np.mean(np.exp(1j * ang))) / (2 * np.pi)
    return float(off), float(440 * 2 ** (off / 1200))


def tonalidad(f0_cents, duraciones=None):
    """Tonalidad por correlación del histograma de clases de nota con los perfiles de Krumhansl-Kessler,
    después de corregir el desvío de afinación. Devuelve (raiz 0-11, 'mayor'|'menor', confianza 0-1, segunda opción)."""
    c = np.asarray(f0_cents, float)
    off, _ = desvio_afinacion(c)
    pc = np.mod(np.round((c - off) / 100), 12).astype(int)
    w = np.ones_like(c) if duraciones is None else np.asarray(duraciones, float)
    hist = np.bincount(pc, weights=w, minlength=12)
    puntajes = []
    for raiz in range(12):
        for modo, perfil in (("mayor", MAYOR), ("menor", MENOR)):
            puntajes.append((np.corrcoef(hist, np.roll(perfil, raiz))[0, 1], raiz, modo))
    puntajes.sort(reverse=True)
    (r1, raiz, modo), (r2, raiz2, modo2) = puntajes[0], puntajes[1]
    confianza = float(np.clip((r1 - r2) / max(1e-9, 1 - r2) * 3, 0, 1))
    return raiz, modo, confianza, (raiz2, modo2)


if __name__ == "__main__":
    ok = 0
    # Modo simple: extremos con sentido
    duro, suave = modo_simple(1, 0), modo_simple(0.3, 1)
    assert duro["velocidad_ms"] <= 0.2 and duro["vibrato_natural_pct"] == 0 and duro["flex_cents"] == 0; ok += 1
    assert suave["velocidad_ms"] > 150 and suave["vibrato_natural_pct"] == 100; ok += 1
    # Curva: pasa por los puntos y no se pasa entre puntos monótonos
    pts = [(0.0, 6200), (0.1, 6230), (0.3, 6300), (0.5, 6300)]
    t = np.linspace(0, 0.5, 501)
    cv = curva_por_puntos(t, pts)
    assert all(abs(curva_por_puntos([pt], pts)[0] - v) < 1e-9 for pt, v in pts); ok += 1
    assert cv.max() <= 6300 + 1e-9 and np.all(np.diff(cv) >= -1e-9); ok += 1
    # Vibrato: 0 lo quita, 2 lo duplica, la tendencia queda
    tt = np.arange(200) / 100
    f0 = 6200 + 30 * np.sin(2 * np.pi * 5.5 * tt)
    assert np.ptp(escalar_vibrato(f0, 0)[30:170]) < 12; ok += 1
    assert np.ptp(escalar_vibrato(f0, 2)[30:170]) > 1.6 * np.ptp(f0[30:170]); ok += 1
    # Mover y estirar con límites
    a, b = mover_nota(0.1, 0.4, -0.3); assert abs(a) < 1e-12 and abs(b - 0.3) < 1e-12; ok += 1
    assert estirar_nota(1.0, 1.1, 0.01)[1] - 1.0 >= 0.03 - 1e-12; ok += 1
    # Desvío: una voz afinada a La 432 Hz (unos -31.8 cents) se detecta
    rng = np.random.default_rng(2)
    notas = rng.choice([62, 64, 65, 67, 69, 70, 72], 300)
    off_real = 1200 * np.log2(432 / 440)
    cents = notas * 100 + off_real + rng.normal(0, 8, 300)
    off, la = desvio_afinacion(cents)
    assert abs(off - off_real) < 3 and abs(la - 432) < 1; ok += 1
    # Tonalidad: Re menor (con Do# de sensible) aun desafinada a 432
    melodia = rng.choice([62, 64, 65, 67, 69, 70, 61, 62, 69, 65], 400)
    raiz, modo, conf, _ = tonalidad(melodia * 100 + off_real + rng.normal(0, 8, 400))
    assert (NOMBRES[raiz], modo) == ("Re", "menor"), (NOMBRES[raiz], modo); ok += 1
    print(f"{ok} pruebas OK  desvío detectado {off:.1f} ct (La = {la:.1f} Hz)")
