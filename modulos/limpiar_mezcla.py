"""Referencia del modo RÁPIDO de LIMPIAR: cómo se mezcla la máscara de la red neuronal.
La red (DeepFilterNet, RNNoise u otra) solo entrega una máscara voz/ambiente por frecuencia y tiempo.
Todo lo demás (bandas, perilla principal, compuerta, ganancia por banda) es esta lógica,
que sigue el flujo de señal descrito en el manual de Clarity Vx Pro. Ejecutar: python3 limpiar_mezcla.py
"""
import numpy as np

CORTES_6 = [80, 300, 1000, 3500, 8000]   # cinco cortes = seis bandas (valores por defecto del manual)


def bandas_de_bins(freqs, cortes=CORTES_6):
    """Índice de banda (0..5) para cada bin de la STFT."""
    return np.searchsorted(np.array(cortes), freqs, side="right")


def maestro_de_proceso(faders, maestro):
    """Mueve las 6 bandas juntas conservando proporciones; convergen en 0 y 100 y vuelven al centro (50 = sin cambio).
    faders y resultado en 0..1."""
    f = np.asarray(faders, float)
    if maestro >= 50:
        t = (maestro - 50) / 50.0          # 0..1 hacia arriba
        return f + (1 - f) * t
    t = (50 - maestro) / 50.0              # 0..1 hacia abajo
    return f * (1 - t)


def reflejos(mascara, frame_ms, release_ms):
    """Release de la máscara de VOZ: cuando la voz termina, la máscara baja despacio en lugar de cortar,
    y así se conservan las colas y la sala natural de cada frase (como el control Reflections de Clarity)."""
    if release_ms <= 0:
        return mascara
    a = np.exp(-frame_ms / release_ms)
    out = mascara.copy()
    for t in range(1, mascara.shape[1]):
        out[:, t] = np.maximum(mascara[:, t], a * out[:, t - 1])
    return out


def procesar(X, freqs, mascara_voz, principal=100, faders=(1,)*6, maestro=50, ganancias_db=(0,)*6,
             vocal_activa=None, compuerta_mix=0.0, reflejos_ms=0.0, frame_ms=10.0):
    """X: STFT compleja (bins x frames). mascara_voz: 0..1, 1 = voz.
    principal: -100 (solo ambiente) .. 0 (sin proceso) .. +100 (solo voz)."""
    mascara_voz = reflejos(mascara_voz, frame_ms, reflejos_ms)
    banda = bandas_de_bins(freqs)
    fad = maestro_de_proceso(faders, maestro)[banda][:, None]       # cuánto proceso por bin (solo reduce)
    voz = X * mascara_voz
    amb = X - voz
    p = abs(principal) / 100.0 * fad                                 # la perilla principal limita todo
    if principal >= 0:
        Y = voz + amb * (1 - p)                                      # quita ambiente
    else:
        Y = amb + voz * (1 - p)                                      # quita voz
    # Compuerta de ambiente: solo activa si queda ambiente (0 < principal < 100 o algún fader < 1)
    gate_activa = 0 < principal and (principal < 100 or np.any(fad < 1))
    if gate_activa and vocal_activa is not None and compuerta_mix > 0:
        sin_voz = ~np.asarray(vocal_activa)[None, :]
        Y = np.where(sin_voz, voz + (Y - voz) * (1 - compuerta_mix), Y)
    # Ganancia pura por banda: Q infinito, sin derrame entre bandas (se aplica por bin)
    g = (10 ** (np.asarray(ganancias_db, float) / 20))[banda][:, None]
    return Y * g


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    freqs = np.linspace(0, 24000, 513)
    X = rng.normal(size=(513, 40)) + 1j * rng.normal(size=(513, 40))
    M = rng.uniform(0, 1, size=(513, 40))
    voz, amb = X * M, X - X * M
    ok = 0
    assert np.allclose(procesar(X, freqs, M, principal=0), X); ok += 1                 # 0 = sin proceso
    assert np.allclose(procesar(X, freqs, M, principal=100), voz); ok += 1             # +100 = solo voz
    assert np.allclose(procesar(X, freqs, M, principal=-100), amb); ok += 1            # -100 = solo ambiente
    # Un fader de banda solo reduce el proceso (devuelve ambiente), nunca agrega
    Y = procesar(X, freqs, M, principal=100, faders=(1, 1, 0.5, 1, 1, 1))
    b2 = bandas_de_bins(freqs) == 2
    assert np.allclose(Y[b2], voz[b2] + amb[b2] * 0.5); ok += 1
    # Maestro: conserva proporciones, converge en extremos y vuelve al centro
    f = np.array([1, .8, .5, .5, .8, 1])
    assert np.allclose(maestro_de_proceso(f, 50), f); ok += 1
    assert np.allclose(maestro_de_proceso(f, 0), 0) and np.allclose(maestro_de_proceso(f, 100), 1); ok += 1
    # Ganancia pura: +6 dB en la banda 4 no toca ningún bin de otra banda
    Y0 = procesar(X, freqs, M, principal=100)
    Y6 = procesar(X, freqs, M, principal=100, ganancias_db=(0, 0, 0, 0, 6, 0))
    b4 = bandas_de_bins(freqs) == 4
    assert np.allclose(Y6[~b4], Y0[~b4]) and np.allclose(np.abs(Y6[b4]) / np.abs(Y0[b4]), 10 ** (6 / 20)); ok += 1
    # Compuerta: en tramos sin voz quita el ambiente que quedaba; con principal=100 no actúa
    va = np.array([True] * 20 + [False] * 20)
    Yg = procesar(X, freqs, M, principal=60, vocal_activa=va, compuerta_mix=1.0)
    assert np.allclose(Yg[:, 20:], voz[:, 20:]); ok += 1
    assert np.allclose(procesar(X, freqs, M, principal=100, vocal_activa=va, compuerta_mix=1.0), voz); ok += 1
    # Reflejos: la máscara de ambiente cae despacio, no de golpe
    m = np.zeros((1, 10)); m[0, 0] = 1
    r = reflejos(m, 10, 50)[0]
    assert r[1] > 0.5 and r[5] < r[1]; ok += 1
    # Reflejos integrados: con reflejos la cola de la voz se conserva más que sin ellos
    Mc = np.zeros((513, 40)); Mc[:, :10] = 1
    sin_r = np.abs(procesar(X, freqs, Mc, principal=100))[:, 11].mean()
    con_r = np.abs(procesar(X, freqs, Mc, principal=100, reflejos_ms=80))[:, 11].mean()
    assert con_r > sin_r; ok += 1
    print(f"{ok} pruebas OK")
