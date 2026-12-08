"""Referencia de SINCRONIZAR: alinear un doble (dub) a una guía en tiempo y, opcionalmente, en tono.
Método: rasgos espectrales que no dependen del tono ni del volumen + DTW (alineamiento temporal dinámico,
Sakoe y Chiba, 1978) con pendiente limitada entre 1/2 y 2 (nunca más del doble de estiramiento ni de compresión,
el mismo límite que documentaba VocAlign). Encima: tightness, tolerancia, puntos de sincronía, zonas protegidas
y ajuste de tono que distingue dobles de armonías. Ejecutar: python3 sincronizar_dtw.py
"""
import numpy as np

SR = 48000
HOP = 480          # 10 ms
WIN = 1024


# ---------- 1. Rasgos: forma del espectro, sin volumen ni tono ----------
def rasgos(x, sr=SR, n_bandas=24):
    """Energía en bandas logarítmicas (100 Hz a 8 kHz), en dB, menos su media por cuadro (quita el volumen).
    Las bandas son anchas, así que el tono exacto casi no influye: un doble a la tercera se alinea igual."""
    n = 1 + (len(x) - WIN) // HOP
    ventana = np.hanning(WIN)
    marcos = np.stack([x[i * HOP:i * HOP + WIN] * ventana for i in range(n)])
    esp = np.abs(np.fft.rfft(marcos, axis=1)) ** 2
    f = np.fft.rfftfreq(WIN, 1 / sr)
    bordes = np.geomspace(100, 8000, n_bandas + 1)
    bandas = np.stack([esp[:, (f >= a) & (f < b)].sum(axis=1) for a, b in zip(bordes[:-1], bordes[1:])], axis=1)
    db = 10 * np.log10(bandas + 1e-10)
    silencio = db.max(axis=1) < db.max() - 60
    db = db - db.mean(axis=1, keepdims=True)
    db[silencio] = 0.0
    return db / (np.linalg.norm(db, axis=1, keepdims=True) + 1e-9), silencio


# ---------- 2. DTW con pendiente limitada ----------
def dtw(G, D, banda=None):
    """G: rasgos de la guía (n x k), D: del doble (m x k). Pasos permitidos: (1,1), (1,2), (2,1).
    Devuelve el camino [(i_guia, j_doble)]. Vectorizado por filas."""
    n, m = len(G), len(D)
    C = 1 - G @ D.T                                   # distancia coseno
    if banda:
        i, j = np.indices((n, m))
        C = np.where(np.abs(i * m / n - j) > banda, np.inf, C)
    INF = np.inf
    A = np.full((n + 2, m + 2), INF)
    A[1, 1] = C[0, 0]
    P = np.zeros((n + 2, m + 2), dtype=np.int8)
    for i in range(2, n + 1):                         # la fila 1 solo tiene el inicio (0, 0)
        diag = A[i - 1, 0:m + 1]                      # (i-1, j-1)
        sal_d = np.concatenate(([INF], A[i - 1, 0:m]))      # (i-1, j-2)
        sal_g = A[i - 2, 0:m + 1]                     # (i-2, j-1)
        opciones = np.stack([diag, sal_d, sal_g])
        k = np.argmin(opciones, axis=0)
        costo = np.concatenate((C[i - 1, :], [INF]))
        A[i, 1:m + 2] = costo + opciones[k, np.arange(m + 1)]
        P[i, 1:m + 2] = k
    i, j = n, m
    if not np.isfinite(A[i, j]):
        raise ValueError("duraciones incompatibles: el doble mide menos de la mitad o más del doble que la guía")
    camino = [(i - 1, j - 1)]
    while (i, j) != (1, 1):
        k = P[i, j]
        i, j = (i - 1, j - 1) if k == 0 else (i - 1, j - 2) if k == 1 else (i - 2, j - 1)
        camino.append((i - 1, j - 1))
    return camino[::-1]


def mapa(camino, m):
    """Para cada cuadro del doble, a qué cuadro de la guía debe ir (función creciente)."""
    destino = np.zeros(m)
    for j in range(m):
        destino[j] = np.mean([i for i, jj in camino if jj == j]) if any(jj == j for _, jj in camino) else np.nan
    idx = np.arange(m)
    validos = ~np.isnan(destino)
    destino = np.interp(idx, idx[validos], destino[validos])
    return np.maximum.accumulate(destino)


# ---------- 3. Controles: tightness, tolerancia, sync points, zonas protegidas ----------
def alinear(guia, doble, tightness=1.0, tolerancia_ms=0.0, sync_points=(), zonas_protegidas=(), banda=None):
    """Devuelve, en segundos, a qué tiempo debe ir cada cuadro del doble.
    sync_points: [(t_doble, t_guia)] que se respetan exactamente. zonas_protegidas: [(t0, t1)] del doble, intactas."""
    G, _ = rasgos(guia)
    D, _ = rasgos(doble)
    m = len(D)
    cortes = [(0, 0)] + sorted((int(round(td * 100)), int(round(tg * 100))) for td, tg in sync_points) + [(m, len(G))]
    destino = np.zeros(m)
    for (j0, i0), (j1, i1) in zip(cortes[:-1], cortes[1:]):
        if j1 - j0 < 2 or i1 - i0 < 2:
            destino[j0:j1] = np.linspace(i0, i1, j1 - j0, endpoint=False)
            continue
        c = dtw(G[i0:i1], D[j0:j1], banda)
        destino[j0:j1] = i0 + mapa(c, j1 - j0)
    desvio = destino - np.arange(m)
    tol = tolerancia_ms / 10.0
    desvio = np.where(np.abs(desvio) < tol, 0.0, desvio)            # diferencias naturales pequeñas: se respetan
    desvio = np.convolve(desvio, np.ones(5) / 5, mode="same")       # sin saltos bruscos
    salida = np.arange(m) + tightness * desvio
    for t0, t1 in zonas_protegidas:                                  # zona protegida: tiempo original, sin estirar
        a, b = int(t0 * 100), min(int(t1 * 100), m)
        salida[a:b] = salida[a] + np.arange(b - a)
    salida = np.maximum.accumulate(salida)
    for td, tg in sync_points:                                       # los puntos de sincronía mandan
        salida[min(int(round(td * 100)), m - 1)] = tg * 100
    return salida / 100.0


# ---------- 4. Ajuste de tono (como el Match de Revoice Pro 5) ----------
def _suavizar(x, n):
    n = max(1, int(n))
    k = np.ones(n) / n
    pad = np.pad(x, (n // 2, n - 1 - n // 2), mode="edge")
    return np.convolve(pad, k, mode="valid")


def ajustar_tono(f0_doble, f0_guia_alineada, modo_smart="todo", modo_objetivo="absoluto",
                 afinacion=1.0, ajuste_fino=1.0, umbral_unisono=150, ventana=20, rejilla=None, fps=100):
    """Ajusta la curva de tono del doble (en cents) a la de la guía ya alineada en el tiempo.

    modo_smart (SmartPitch, decidido POR TRAMO, no para toda la pista):
      'todo'            todo se iguala a la guía
      'solo_unisono'    se igualan los tramos al unísono; las armonías quedan intactas
      'unisono_y_afinar' se igualan los unísonos y las armonías se afinan a la escala (rejilla de AFINAR)
    modo_objetivo: 'absoluto' | 'octava' (permite saltos de octava naturales) | 'relativo' (respeta el
      desfase del inicio de la frase) | 'monotono' (todo al tono promedio)
    afinacion: cuánto se copia la afinación de largo plazo (0 a 1). ajuste_fino: cuánto se copian las
      variaciones cortas, como el vibrato (0 a 1). Son independientes, como Tuning y Fit en Revoice."""
    d, g = np.asarray(f0_doble, float), np.asarray(f0_guia_alineada, float)
    if modo_objetivo == "monotono":
        objetivo = np.full_like(d, np.mean(g))
    elif modo_objetivo == "octava":
        objetivo = g + 1200 * np.round((d - g) / 1200)
    elif modo_objetivo == "relativo":
        objetivo = g + (d[:ventana].mean() - g[:ventana].mean())
    else:
        objetivo = g.copy()
    dif_local = _suavizar(d - g, ventana)                       # ¿unísono o armonía? decidido por tramo
    unisono = np.abs(dif_local) < umbral_unisono
    if modo_smart in ("solo_unisono", "unisono_y_afinar"):
        objetivo = np.where(unisono, objetivo, d)
        if modo_smart == "unisono_y_afinar" and rejilla is not None:
            afinado = np.array([rejilla.destino(c)[0] if rejilla.destino(c)[0] is not None else c for c in d])
            objetivo = np.where(unisono, objetivo, afinado)
    corr = objetivo - d
    largo = _suavizar(corr, fps * 0.3)                          # tendencia de ~300 ms = afinación
    corto = corr - largo                                        # el resto = vibrato y detalles
    return d + afinacion * largo + ajuste_fino * corto, unisono


# ---------- 5. Igualar nivel (Level de Revoice) ----------
def igualar_nivel(nivel_doble_db, nivel_guia_db, fuerza=1.0, mantener_promedio=True, ataque_s=0.01, caida_s=0.03,
                  fps=100):
    """Copia la envolvente de volumen de la guía al doble. Ataque y caída suavizan subidas y bajadas
    (valores de partida del manual: 0.01 s y 0.03 s). Con mantener_promedio, el doble conserva su nivel medio."""
    d, g = np.asarray(nivel_doble_db, float), np.asarray(nivel_guia_db, float)
    objetivo = g - (g.mean() - d.mean()) if mantener_promedio else g
    ganancia = fuerza * (objetivo - d)
    a_sub, a_baj = np.exp(-1 / (ataque_s * fps)), np.exp(-1 / (caida_s * fps))
    salida, prev = np.empty_like(ganancia), ganancia[0]
    for i, x in enumerate(ganancia):
        a = a_sub if x > prev else a_baj
        prev = a * prev + (1 - a) * x
        salida[i] = prev
    return d + salida


# ---------- 6. Límite de desplazamiento (Max Shift) ----------
def limitar_desplazamiento(salida_s, max_ms, suave=True):
    """Ningún punto del doble se mueve más de max_ms de su lugar original. Con 'suave', el límite es
    elástico (se acerca al tope sin chocar), como el Soft Limiting de Revoice."""
    t = np.arange(len(salida_s)) / 100.0
    desp = (np.asarray(salida_s) - t) * 1000
    if suave:
        desp = max_ms * np.tanh(desp / max_ms)
    else:
        desp = np.clip(desp, -max_ms, max_ms)
    return np.maximum.accumulate(t + desp / 1000)


# ---------- pruebas con sílabas sintéticas ----------
def silaba(dur, centro_hz, rng, f0=220.0):
    """Sílaba: tono armónico con una 'vocal' (formante) en centro_hz."""
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f0 * h * t) * np.exp(-((f0 * h - centro_hz) / 500) ** 2) for h in range(1, 40))
    return s * np.hanning(len(t)) + rng.normal(0, 1e-4, len(t))


def frase(duraciones, silencios, centros, f0, rng):
    partes, inicios, t = [], [], 0.0
    for d, sil, c in zip(duraciones, silencios, centros):
        partes.append(np.zeros(int(sil * SR))); t += sil
        inicios.append(t)
        partes.append(silaba(d, c, rng, f0)); t += d
    partes.append(np.zeros(int(0.2 * SR)))
    return np.concatenate(partes), inicios


if __name__ == "__main__":
    rng = np.random.default_rng(7)
    centros = [700, 1800, 400, 2600, 1100, 900]
    guia, ini_g = frase([0.30, 0.25, 0.40, 0.20, 0.35, 0.30], [0.10, 0.08, 0.10, 0.06, 0.12, 0.08], centros, 220, rng)
    # Doble: entra tarde, alarga y acorta sílabas, y canta una tercera arriba (277 Hz): debe alinear igual
    doble, ini_d = frase([0.36, 0.22, 0.46, 0.17, 0.40, 0.27], [0.16, 0.05, 0.14, 0.09, 0.08, 0.11], centros, 277, rng)
    ok = 0
    sal = alinear(guia, doble)
    error_ms = [abs(np.interp(td, np.arange(len(sal)) / 100, sal) - tg) * 1000 for td, tg in zip(ini_d, ini_g)]
    antes_ms = [abs(td - tg) * 1000 for td, tg in zip(ini_d, ini_g)]
    assert max(error_ms) < 30, (error_ms, antes_ms); ok += 1                 # inicios alineados a menos de 30 ms
    assert np.mean(error_ms) < np.mean(antes_ms) / 2; ok += 1               # mucho mejor que sin alinear
    pend = np.diff(sal) * 100
    assert pend.min() >= 0; ok += 1                                         # nunca retrocede
    # Tightness 0 = sin cambios
    assert np.allclose(alinear(guia, doble, tightness=0.0), np.arange(len(sal)) / 100); ok += 1
    # Punto de sincronía: se respeta exactamente
    s2 = alinear(guia, doble, sync_points=[(ini_d[3], ini_g[3])])
    assert abs(s2[int(round(ini_d[3] * 100))] - ini_g[3]) < 1e-9; ok += 1
    # Zona protegida: dentro, el doble conserva su ritmo (pendiente 1)
    s3 = alinear(guia, doble, zonas_protegidas=[(1.0, 1.4)])
    assert np.allclose(np.diff(s3[100:140]), 0.01); ok += 1
    # Duraciones imposibles (más del doble): error claro, no un resultado absurdo
    try:
        dtw(rasgos(guia)[0][:50], rasgos(doble)[0][:160]); raise SystemExit("aceptó un estiramiento imposible")
    except ValueError:
        ok += 1
    # Tono: el error que corrigen los manuales: un doble MAYORMENTE al unísono con UNA nota de armonía.
    # Antes se decidía para toda la pista; ahora se decide por tramo (SmartPitch).
    t = np.arange(300) / 100
    guia_f0 = 5700 + 30 * np.sin(2 * np.pi * 5 * t)
    doble_f0 = np.full(300, 5670.0); doble_f0[120:180] = 6080.0             # tramo de armonía (tercera)
    sal, uni = ajustar_tono(doble_f0, guia_f0, modo_smart="solo_unisono")
    assert np.allclose(sal[20:100], guia_f0[20:100], atol=1); ok += 1       # unísono: copia la guía
    assert np.allclose(sal[135:165], 6080.0, atol=1); ok += 1              # armonía: intacta
    todo, _ = ajustar_tono(doble_f0, guia_f0, modo_smart="todo")
    assert np.abs(todo[135:165] - guia_f0[135:165]).max() < 2; ok += 1      # 'todo' sí la aplasta (es su función)
    # Afinación y ajuste fino independientes: solo afinación = centra sin copiar el vibrato
    solo_af, _ = ajustar_tono(np.full(300, 5670.0), guia_f0, afinacion=1.0, ajuste_fino=0.0)
    assert abs(np.median(solo_af[50:250]) - 5700) < 3 and np.ptp(solo_af[50:250]) < 20; ok += 1
    # Modo octava: un doble una octava abajo se iguala sin subirlo de octava
    octa, _ = ajustar_tono(np.full(300, 4480.0), guia_f0, modo_objetivo="octava", modo_smart="todo")
    assert abs(np.median(octa) - 4500) < 3; ok += 1
    # Unísono + afinar armonías a la escala de AFINAR
    from afinar_escala import Rejilla
    rej = Rejilla.desde_escala_12(2, "mayor")                                # Re mayor: la armonía a Fa# (6600)
    d2 = doble_f0.copy(); d2[120:180] = 6630.0
    af, _ = ajustar_tono(d2, guia_f0, modo_smart="unisono_y_afinar", rejilla=rej)
    assert np.allclose(af[135:165], 6600.0, atol=2); ok += 1
    # Nivel: copia la envolvente de la guía conservando el promedio del doble
    g_niv = np.concatenate([np.full(50, -20.0), np.full(50, -8.0)])
    n_sal = igualar_nivel(np.full(100, -14.0), g_niv)
    assert n_sal[90] > n_sal[40] + 10 and abs(n_sal.mean() - (-14.0)) < 1.5; ok += 1
    # Límite de desplazamiento: nada se mueve más de 40 ms
    lim = limitar_desplazamiento(sal_alineado := alinear(guia, doble), 40)
    assert np.max(np.abs(lim - np.arange(len(lim)) / 100)) <= 0.0401; ok += 1
    print(f"{ok} pruebas OK  error medio {np.mean(error_ms):.1f} ms (antes {np.mean(antes_ms):.1f} ms)")
