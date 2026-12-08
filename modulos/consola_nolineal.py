"""Referencia del carácter de consola (canal + bus) inspirado en el manual de Waves NLS.
La "no linealidad" sale de pequeñas diferencias entre canales: respuesta en frecuencia, armónicos y ruido.
Cada carácter tiene un banco de 32 variantes de canal; cada instancia toma una distinta.
Ejecutar: python3 consola_nolineal.py
"""
import zlib
import numpy as np

SR = 48000
CARACTERES = {
    # par = proporción de armónicos pares (transformador/clase A los favorece), caida = decaimiento entre armónicos
    "britanico_clasico": {"par": 0.65, "caida": 0.55, "inclinacion_db": 0.25, "ruido_dbfs": -92, "headroom_db": 22},
    "britanico_vca":     {"par": 0.35, "caida": 0.45, "inclinacion_db": -0.15, "ruido_dbfs": -95, "headroom_db": 20},
    "americano_discreto": {"par": 0.45, "caida": 0.50, "inclinacion_db": 0.10, "ruido_dbfs": -94, "headroom_db": 24},
}


def variante(caracter, indice):
    """Variante de canal 0..31, determinista: la misma variante suena siempre igual."""
    base = CARACTERES[caracter]
    rng = np.random.default_rng(zlib.crc32(f"{caracter}:{indice}".encode()))  # estable entre sesiones
    return {
        "par": float(np.clip(base["par"] + rng.normal(0, 0.05), 0, 1)),
        "caida": float(np.clip(base["caida"] + rng.normal(0, 0.04), 0.2, 0.9)),
        "inclinacion_db": base["inclinacion_db"] + rng.normal(0, 0.08),   # diferencias leves de respuesta
        "ruido_dbfs": base["ruido_dbfs"] + rng.normal(0, 1.0),
        "headroom_db": base["headroom_db"],
        "semilla_ruido": int(rng.integers(0, 2**31)),
    }


def _curva(y, v):
    impar = np.tanh(y)
    par = y + v["caida"] * 0.5 * y ** 2
    return (1 - v["par"]) * impar + v["par"] * np.tanh(par)


def compensacion(drive, v, mic=False, ref_dbfs=-18.0):
    """Ganancia de compensación FIJA para un drive dado, calibrada con un seno a nivel de referencia.
    Antes se calculaba sobre cada bloque de audio, lo que en tiempo real haría 'bombear' el volumen."""
    headroom = v["headroom_db"] - (12 if mic else 0)
    g_in = 10 ** ((drive - headroom) / 20.0) * 4.0
    t = np.arange(4800) / SR
    s = 10 ** (ref_dbfs / 20) * np.sqrt(2) * np.sin(2 * np.pi * 1000 * t)
    y = _curva(s * g_in, v)
    y = y - np.mean(y)
    return g_in, np.sqrt(np.mean(s ** 2)) / (np.sqrt(np.mean(y ** 2)) + 1e-12)


def saturar(x, drive, v, mic=False):
    """Drive 0..12: sube la entrada y baja el headroom interno; la compensación es fija (no depende del bloque)."""
    g_in, comp = compensacion(drive, v, mic)
    y = x * g_in
    y = _curva(y, v) - _curva(np.zeros(1), v)[0]                # sin desplazamiento DC en silencio
    return y * comp


def inclinar(x, db):
    """Inclinación espectral mínima (un paso alto o bajo de primer orden mezclado): diferencia de respuesta entre canales."""
    a = np.exp(-2 * np.pi * 3000 / SR)
    lp = np.empty_like(x); acc = 0.0
    for i, s in enumerate(x):
        acc = (1 - a) * s + a * acc; lp[i] = acc
    hp = x - lp
    k = 10 ** (db / 20.0) - 1
    return x + k * hp


def canal(x, caracter, indice, drive=0.0, salida_db=0.0, ruido=True, mic=False, grupo=None):
    """Un canal. grupo: dict con drive y trim que se SUMAN, y 'caracter' que reemplaza salvo 'INDIV'."""
    if grupo:
        drive += grupo.get("drive", 0)
        salida_db += grupo.get("trim", 0)
        if grupo.get("caracter", "INDIV") != "INDIV":
            caracter = grupo["caracter"]
    v = variante(caracter, indice)
    y = inclinar(saturar(x, drive, v, mic), v["inclinacion_db"])
    if ruido:
        rng = np.random.default_rng(v["semilla_ruido"])
        y = y + rng.normal(0, 10 ** (v["ruido_dbfs"] / 20), size=y.shape)
    return y * 10 ** (salida_db / 20)


def thd(y, f0):
    spec = np.abs(np.fft.rfft(y * np.hanning(len(y))))
    k = int(round(f0 * len(y) / SR))
    fund = spec[k - 2:k + 3].max()
    arm = [spec[n * k - 2:n * k + 3].max() for n in range(2, 6)]
    return np.sqrt(np.sum(np.square(arm))) / fund, arm


if __name__ == "__main__":
    t = np.arange(SR // 2) / SR
    seno = 0.5 * np.sin(2 * np.pi * 1000 * t)
    ok = 0
    # Más drive = más armónicos, mismo nivel (compensación)
    t0, _ = thd(canal(seno, "britanico_clasico", 3, drive=0, ruido=False), 1000)
    t12, arm = thd(canal(seno, "britanico_clasico", 3, drive=12, ruido=False), 1000)
    assert t12 > t0 * 3, (t0, t12); ok += 1
    y12 = canal(seno, "britanico_clasico", 3, drive=12, ruido=False)
    assert abs(np.sqrt(np.mean(y12**2)) / np.sqrt(np.mean(seno**2)) - 1) < 0.1; ok += 1
    # El clásico tiene más segundo armónico relativo que el VCA
    _, a_cl = thd(canal(seno, "britanico_clasico", 3, drive=10, ruido=False), 1000)
    _, a_vca = thd(canal(seno, "britanico_vca", 3, drive=10, ruido=False), 1000)
    assert a_cl[0] / (a_cl[1] + 1e-12) > a_vca[0] / (a_vca[1] + 1e-12); ok += 1
    # Variantes: deterministas y distintas entre sí (la "no linealidad" entre canales)
    assert variante("britanico_vca", 7) == variante("britanico_vca", 7); ok += 1
    a, b = canal(seno, "britanico_vca", 1, drive=6, ruido=False), canal(seno, "britanico_vca", 2, drive=6, ruido=False)
    d = np.sqrt(np.mean((a - b) ** 2)) / np.sqrt(np.mean(a**2))
    assert 1e-4 < d < 0.1, d; ok += 1
    # Grupo: drive se suma (8 + 5 = 13 como en el manual) y el carácter del grupo reemplaza salvo INDIV
    g1 = canal(seno, "britanico_vca", 4, drive=8, ruido=False, grupo={"drive": 5, "caracter": "INDIV"})
    g2 = canal(seno, "britanico_vca", 4, drive=13, ruido=False)
    assert np.allclose(g1, g2); ok += 1
    g3 = canal(seno, "britanico_vca", 4, drive=8, ruido=False, grupo={"caracter": "americano_discreto"})
    assert np.allclose(g3, canal(seno, "americano_discreto", 4, drive=8, ruido=False)); ok += 1
    # Sin bombeo: procesar en bloques da EXACTAMENTE lo mismo que procesar todo junto
    entero = canal(seno, "britanico_vca", 2, drive=9, ruido=False)
    bloques = np.concatenate([saturar(seno[i:i + 512], 9, variante("britanico_vca", 2)) for i in range(0, len(seno), 512)])
    assert np.allclose(inclinar(bloques, variante("britanico_vca", 2)["inclinacion_db"]), entero); ok += 1
    # Ruido apagable y muy bajo
    r = canal(np.zeros(SR // 4), "britanico_clasico", 0) 
    assert 20 * np.log10(np.sqrt(np.mean(r**2))) < -85; ok += 1
    print(f"{ok} pruebas OK")
