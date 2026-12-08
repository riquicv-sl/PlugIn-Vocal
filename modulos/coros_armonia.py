"""Referencia del módulo COROS: generación de notas, intervalos diatónicos, mapas de acordes.
Usa la misma rejilla de escalas que AFINAR (afinar_escala.Rejilla), así afinador y coros
nunca discrepan sobre qué notas son legales. Ejecutar: python3 coros_armonia.py
"""
from afinar_escala import Rejilla, LEGALES, QUITADA_ARRIBA, QUITADA_ABAJO, LIBRE

# ---------- 1. Generador de notas (voz -> notas), con tolerancia en cents y tiempo ----------
def generar_notas(curva, paso_ms=10, tol_cents=50, tol_ms=100, min_midi=31):
    """curva: lista de tonos en cents (None = silencio). Devuelve [(inicio_ms, midi)].
    Una nota nueva nace solo si el tono se aleja más de tol_cents durante más de tol_ms."""
    notas, actual, desvio_desde = [], None, None
    for i, c in enumerate(curva):
        t = i * paso_ms
        if c is None or c < min_midi * 100:
            actual, desvio_desde = None, None
            continue
        cand = int(round(c / 100))
        if actual is None:
            actual = cand; notas.append((t, actual)); continue
        if abs(c - actual * 100) > tol_cents:
            desvio_desde = t if desvio_desde is None else desvio_desde
            if t - desvio_desde >= tol_ms:
                actual = cand; notas.append((t, actual)); desvio_desde = None
        else:
            desvio_desde = None
    return notas


# ---------- 2. Cuantizar a la escala (legal, sube, baja) ----------
def a_escala(rejilla, grado):
    """Lleva un grado de la rejilla (en semitonos para 12, en cuartos de tono para 24) a la escala,
    con la misma regla del afinador (activa, quitada, arriba, abajo, libre)."""
    n = rejilla.n
    estado = rejilla.estados[grado % n]
    if estado in LEGALES:
        return grado
    legales = [m for m in range(grado - n, grado + n + 1) if rejilla.estados[m % n] in LEGALES]
    if not legales:
        return grado
    arriba = [m for m in legales if m > grado]
    abajo = [m for m in legales if m < grado]
    if estado == QUITADA_ARRIBA and arriba:
        return min(arriba)
    if estado == QUITADA_ABAJO and abajo:
        return max(abajo)
    return min(legales, key=lambda m: (abs(m - grado), m))


# ---------- 3. Intervalo diatónico: "una tercera arriba dentro de la escala" ----------
def intervalo_diatonico(rejilla, midi, grados):
    """Sube o baja 'grados' notas legales de la escala. +2 = tercera, +4 = quinta, -5 = sexta abajo."""
    base = a_escala(rejilla, midi)
    if not any(e in LEGALES for e in rejilla.estados):
        return base
    paso = 1 if grados > 0 else -1
    m, contados = base, 0
    while contados < abs(grados):
        m += paso
        if rejilla.estados[m % rejilla.n] in LEGALES:
            contados += 1
    return m


# ---------- 4. Mapa de acordes (una nota dispara hasta 8), modos Spread y Fold ----------
def aplicar_mapa(mapa, midi, modo="spread"):
    """mapa: {clase_de_nota: [notas absolutas en la octava de referencia (C3=48..59)]}.
    spread: las notas siguen la octava de la nota entrante. fold: suenan siempre donde se fijaron."""
    destinos = mapa.get(midi % 12, [])
    if modo == "fold":
        return list(destinos)[:8]
    desplaz = (midi // 12 - 4) * 12      # octava de referencia: la de C3 (48)
    return [d + desplaz for d in destinos][:8]


if __name__ == "__main__":
    ok = 0
    # Generador: un vibrato de ±30 cents no crea notas nuevas; un salto real sí
    curva = [6200 + (30 if i % 4 < 2 else -30) for i in range(40)] + [6500] * 30
    notas = generar_notas(curva, tol_cents=50, tol_ms=100)
    assert [n for _, n in notas] == [62, 65], notas; ok += 1

    # Escala: Re mayor
    re_mayor = Rejilla.desde_escala_12(2, "mayor")
    # Tercera diatónica arriba de Re (62) = Fa# (66); de Mi (64) = Sol (67): 4 y 3 semitonos
    assert intervalo_diatonico(re_mayor, 62, 2) == 66; ok += 1
    assert intervalo_diatonico(re_mayor, 64, 2) == 67; ok += 1
    # Quinta diatónica arriba de Do# (61, sensible) = Sol (67): quinta disminuida, correcta en la escala
    assert intervalo_diatonico(re_mayor, 61, 4) == 67; ok += 1
    # Sexta abajo (-5 grados) de La (69) = Do# (61)
    assert intervalo_diatonico(re_mayor, 69, -5) == 61; ok += 1
    # Nota fuera de escala (Fa natural, 65) se cuantiza antes de armonizar
    assert a_escala(re_mayor, 65) in (64, 66); ok += 1
    re_mayor.estados[5] = QUITADA_ARRIBA
    assert a_escala(re_mayor, 65) == 66; ok += 1

    # Mapa de acordes: Re dispara triada Re-Fa#-La en la octava de C3
    mapa = {2: [50, 54, 57]}
    assert aplicar_mapa(mapa, 62, "spread") == [62, 66, 69]; ok += 1
    assert aplicar_mapa(mapa, 62, "fold") == [50, 54, 57]; ok += 1
    # Rejilla de 24 (maqam Rast sobre Do): una "tercera" diatónica sobre Do cae en Mi medio bemol (grado 7)
    rast = Rejilla.cuartos_de_tono(0, [0, 4, 7, 10, 14, 18, 21])
    assert intervalo_diatonico(rast, 120, 2) == 127; ok += 1           # 120 = Do4 en cuartos de tono
    print(f"{ok} pruebas OK")
