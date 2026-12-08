"""Referencia de piezas de MEZCLA tomadas del manual de Nectar 2:
de-esser independiente del nivel, control de respiraciones (modos Ganancia y Objetivo),
compuerta con piso y expansión hacia arriba, y mezcla de compresores en paralelo.
Ejecutar: python3 mezcla_dinamica.py
"""
import numpy as np

SR = 48000


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-12))


# ---------- De-esser independiente del nivel ----------
def deesser_reduccion_db(banda_alta_rms, total_rms, umbral_db=-12.0, max_red_db=12.0):
    """Mide cuánto pesa la energía sobre la frecuencia de corte (2.5 kHz por defecto) respecto de la señal completa.
    Si la proporción supera el umbral, reduce la ganancia de TODA la señal un instante (no solo los agudos),
    por eso no deja al cantante 'ceceando'. La misma 's' se trata igual cantada suave o fuerte."""
    proporcion = db(banda_alta_rms) - db(total_rms)
    exceso = np.maximum(proporcion - umbral_db, 0.0)
    return -np.minimum(exceso, max_red_db)


# ---------- Respiraciones: modos Ganancia y Objetivo ----------
def respiracion_ganancia_db(nivel_resp_db, es_respiracion, modo="objetivo", ganancia_db=-12.0, objetivo_db=-45.0):
    """Ganancia: baja toda respiración la misma cantidad (las suaves pueden desaparecer).
    Objetivo: solo baja las que superan el nivel objetivo, hasta ese nivel (más natural; modo por defecto)."""
    if not es_respiracion:
        return 0.0
    if modo == "ganancia":
        return ganancia_db
    return min(0.0, objetivo_db - nivel_resp_db)


# ---------- Compuerta con piso; ratio < 1 = expansión hacia arriba ----------
def compuerta_curva(nivel_db, umbral_db=-50.0, ratio=4.0, piso_db=-80.0):
    """Debajo del umbral: con ratio > 1 baja (compuerta), con ratio < 1 sube (expansor hacia arriba, da cuerpo).
    El piso limita hasta dónde baja para conservar algo de ambiente."""
    if nivel_db >= umbral_db:
        return nivel_db
    salida = umbral_db + (nivel_db - umbral_db) * ratio
    return max(salida, piso_db) if ratio > 1 else salida


# ---------- Compresión en paralelo ----------
def mezcla_paralela(seco, comp1, comp2=None, mezcla=1.0):
    """Un compresor: mezcla 1 = todo comprimido, 0 = todo seco.
    Dos compresores: mezcla 1 = todo el primero, 0 = todo el segundo (el segundo con su filtro de estantes, el truco 'Motown')."""
    otro = seco if comp2 is None else comp2
    return mezcla * comp1 + (1 - mezcla) * otro


if __name__ == "__main__":
    ok = 0
    # De-esser: la misma 's' (agudos a -6 dB del total, umbral -12) se reduce igual a cualquier volumen
    for escala in (0.01, 0.1, 1.0):
        r = deesser_reduccion_db(0.5 * escala, 1.0 * escala, umbral_db=-12)
        assert abs(r - (-5.9794)) < 1e-3, r
    ok += 1
    assert deesser_reduccion_db(0.05, 1.0) == 0.0; ok += 1                  # vocal normal: no actúa
    # Respiraciones
    assert respiracion_ganancia_db(-60, True, "objetivo", objetivo_db=-45) == 0.0; ok += 1   # suave: se queda
    assert respiracion_ganancia_db(-30, True, "objetivo", objetivo_db=-45) == -15.0; ok += 1 # fuerte: baja a -45
    assert respiracion_ganancia_db(-60, True, "ganancia", ganancia_db=-12) == -12.0; ok += 1 # ganancia: siempre
    assert respiracion_ganancia_db(-20, False) == 0.0; ok += 1
    # Compuerta y expansor
    assert compuerta_curva(-60, -50, 4, -80) == -80; ok += 1                # baja, pero no más que el piso
    assert compuerta_curva(-52, -50, 4, -80) == -58; ok += 1
    assert compuerta_curva(-60, -50, 0.5) == -55; ok += 1                   # ratio < 1: sube las partes bajas
    assert compuerta_curva(-20, -50, 4) == -20; ok += 1                     # encima del umbral: intacto
    # Paralelo
    s, c1, c2 = np.ones(4), np.zeros(4), np.full(4, 2.0)
    assert np.allclose(mezcla_paralela(s, c1, mezcla=0.25), 0.75); ok += 1
    assert np.allclose(mezcla_paralela(s, c1, c2, mezcla=0.25), 1.5); ok += 1
    print(f"{ok} pruebas OK")
