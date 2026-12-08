"""Referencia de ESTILO: aprender el estilo de un cantante y trasplantarlo a otra toma,
copiando sus rasgos (vibrato, ataques desde abajo, caídas, transiciones) pero NO sus errores de afinación.
Funciona porque el convertidor de voz (RVC) sigue la curva de tono de la toma de entrada:
si la curva ya trae el estilo del cliente, el resultado suena con su timbre y su manera de cantar.
Ejecutar: python3 estilo_cliente.py
"""
import numpy as np

FPS = 100  # cuadros de tono por segundo (10 ms)


# ---------- Análisis: perfil de estilo desde notas sostenidas del cliente ----------
def analizar_nota(f0_cents, fps=FPS, ataque_s=0.12):
    """Devuelve rasgos de una nota: centro, ataque (cuánto entra desde abajo o arriba), vibrato (Hz y cents)."""
    f0 = np.asarray(f0_cents, float)
    n_at = int(ataque_s * fps)
    if len(f0) < n_at + int(0.6 * fps):
        return None                                      # nota muy corta para medir vibrato: se ignora
    cuerpo = f0[n_at:]
    centro = float(np.median(cuerpo))
    ataque = float(f0[0] - centro)                       # negativo = entra desde abajo (scoop)
    osc = cuerpo - np.convolve(cuerpo, np.ones(25) / 25, mode="same")
    osc = osc[12:-12]
    espectro = np.abs(np.fft.rfft(osc * np.hanning(len(osc)), n=4096))
    freqs = np.fft.rfftfreq(4096, 1 / fps)
    banda = (freqs > 3) & (freqs < 9)                    # el vibrato humano vive entre 3 y 9 Hz
    rate = float(freqs[banda][np.argmax(espectro[banda])])
    profundidad = float(np.sqrt(2) * np.std(osc))        # amplitud aproximada en cents
    return {"centro": centro, "ataque_cents": ataque, "vibrato_hz": rate, "vibrato_cents": profundidad}


def perfil(notas):
    """Promedia rasgos de varias notas. El 'centro' NO entra en el perfil: la afinación no es estilo."""
    rs = [r for r in (analizar_nota(n) for n in notas) if r is not None]
    if not rs:
        raise ValueError("no hay notas sostenidas suficientes para medir el estilo")
    return {k: float(np.median([r[k] for r in rs])) for k in ("ataque_cents", "vibrato_hz", "vibrato_cents")}


def tendencia_ritmica(inicios_cliente_s, pulsos_s, max_ms=120):
    """Cuánto tiende el cliente a cantar adelantado (negativo) o atrasado (positivo) respecto del pulso, en ms.
    Usa la mediana para no dejarse llevar por las notas muy fuera de tiempo (eso es error, no estilo)."""
    pulsos = np.asarray(pulsos_s)
    desvios = [(t - pulsos[np.argmin(np.abs(pulsos - t))]) * 1000 for t in inicios_cliente_s]
    desvios = [d for d in desvios if abs(d) <= max_ms]
    return float(np.median(desvios)) if desvios else 0.0


def aplicar_tiempo(inicios_guia_s, tendencia_ms, dosis=1.0):
    """Corre los inicios de la guía (ya a tiempo) según la tendencia del cliente."""
    return [t + dosis * tendencia_ms / 1000.0 for t in inicios_guia_s]


# ---------- Síntesis: curva nueva = notas afinadas de la guía + estilo del cliente ----------
def aplicar(notas_guia, perfil_cliente, dosis=1.0, fps=FPS, ataque_s=0.12, retardo_vibrato_s=0.25, rasgos=None):
    """notas_guia: [(midi, duracion_s)] ya afinadas y a tiempo. dosis 0..1 por rasgo o global.
    rasgos: conjunto de rasgos a copiar, p. ej. {'vibrato', 'ataque'}."""
    rasgos = rasgos or {"vibrato", "ataque"}
    curva = []
    for midi, dur in notas_guia:
        n = int(dur * fps)
        t = np.arange(n) / fps
        c = np.full(n, midi * 100.0)
        if "ataque" in rasgos:
            n_at = int(ataque_s * fps)
            env = np.exp(-np.arange(n_at) / (n_at / 4))
            c[:n_at] += dosis * perfil_cliente["ataque_cents"] * env
        if "vibrato" in rasgos:
            sube = np.clip((t - retardo_vibrato_s) / 0.2, 0, 1)        # el vibrato aparece después del ataque
            c += dosis * perfil_cliente["vibrato_cents"] * sube * np.sin(2 * np.pi * perfil_cliente["vibrato_hz"] * t)
        curva.append(c)
    return np.concatenate(curva)


if __name__ == "__main__":
    rng = np.random.default_rng(3)
    # Cliente: vibrato 5.5 Hz de ±40 cents, entra 80 cents desde abajo... y canta 35 cents alto (error)
    def nota_cliente(midi, dur=1.5):
        t = np.arange(int(dur * FPS)) / FPS
        c = midi * 100 + 35 + 40 * np.sin(2 * np.pi * 5.5 * t)
        c[:12] += -80 * np.exp(-np.arange(12) / 3)
        return c + rng.normal(0, 2, len(t))
    p = perfil([nota_cliente(m) for m in (60, 62, 64, 65)])
    ok = 0
    assert abs(p["vibrato_hz"] - 5.5) < 0.3, p; ok += 1
    assert 30 < p["vibrato_cents"] < 50, p; ok += 1
    assert p["ataque_cents"] < -50, p; ok += 1
    assert "centro" not in p; ok += 1                                     # el error de afinación no se copia
    # Guía de Alex ya afinada: Re, Mi, Fa
    curva = aplicar([(62, 1.0), (64, 1.0), (65, 1.0)], p)
    tramo = curva[40:100] - 6200                                          # cuerpo de la primera nota
    assert abs(np.median(tramo)) < 8; ok += 1                             # centrada: sin los +35 del cliente
    assert np.ptp(tramo) > 50; ok += 1                                    # pero con el vibrato del cliente
    assert curva[0] - 6200 < -50; ok += 1                                 # y con su ataque desde abajo
    sin = aplicar([(62, 1.0)], p, dosis=0.0)
    assert np.allclose(sin, 6200); ok += 1                                # dosis 0 = toma original
    # Notas muy cortas se ignoran en lugar de dar números falsos
    assert analizar_nota(np.full(30, 6000.0)) is None; ok += 1
    # Tendencia rítmica: el cliente canta ~40 ms atrasado; una nota 300 ms fuera de tiempo es error y se ignora
    pulsos = np.arange(0, 8, 0.5)
    inicios = [p + 0.04 + rng.normal(0, 0.005) for p in pulsos[:10]] + [2.8]
    tend = tendencia_ritmica(inicios, pulsos)
    assert 30 < tend < 50, tend; ok += 1
    assert abs(aplicar_tiempo([1.0], tend)[0] - (1.0 + tend / 1000)) < 1e-9; ok += 1
    print(f"{ok} pruebas OK  perfil={ {k: round(v, 1) for k, v in p.items()} }")
