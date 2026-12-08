"""Referencia del módulo AFINAR: rejilla de notas, escalas y elección de destino.
Cubre la lógica de escalas del manual de Waves Tune: rejilla de N notas por octava,
afinación por nota en cents, cinco estados por nota y la regla especial de las notas libres.
Uso propio. Sin dependencias. Ejecutar: python3 afinar_escala.py
"""
import math

# Estados por nota (equivalencias con el manual de Waves Tune)
ACTIVA = "activa"          # Legal: corrige a esta nota
QUITADA = "quitada"        # Illegal: va a la nota legal más cercana
QUITADA_ARRIBA = "arriba"  # Illegal: va a la nota legal más cercana por encima
QUITADA_ABAJO = "abajo"    # Illegal: va a la nota legal más cercana por debajo
LIBRE = "libre"            # Bypass: legal, pero si cantas más cerca de ella no se corrige
LEGALES = (ACTIVA, LIBRE)

NOMBRES_12 = ["Do", "Do#", "Re", "Re#", "Mi", "Fa", "Fa#", "Sol", "Sol#", "La", "La#", "Si"]

# Escalas sobre rejilla de 12 (semitonos desde la raíz)
ESCALAS_12 = {
    "cromatica": list(range(12)),
    "mayor": [0, 2, 4, 5, 7, 9, 11],
    "menor_natural": [0, 2, 3, 5, 7, 8, 10],
    "menor_armonica": [0, 2, 3, 5, 7, 8, 11],
    "menor_melodica": [0, 2, 3, 5, 7, 9, 11],
    "dorico": [0, 2, 3, 5, 7, 9, 10],
    "frigio": [0, 1, 3, 5, 7, 8, 10],
    "frigio_dominante": [0, 1, 4, 5, 7, 8, 10],
    "lidio": [0, 2, 4, 6, 7, 9, 11],
    "mixolidio": [0, 2, 4, 5, 7, 9, 10],
    "locrio": [0, 1, 3, 5, 6, 8, 10],
    "pentatonica_mayor": [0, 2, 4, 7, 9],
    "pentatonica_menor": [0, 3, 5, 7, 10],
    "blues": [0, 3, 5, 6, 7, 10],
    "tonos_enteros": [0, 2, 4, 6, 8, 10],
    "disminuida_st": [0, 1, 3, 4, 6, 7, 9, 10],
}

# Afinación justa (cents de desvío respecto del temperado, por grado de la escala mayor)
JUSTA_MAYOR_CENTS = {0: 0.0, 2: 3.9, 4: -13.7, 5: -2.0, 7: 2.0, 9: -15.6, 11: -11.7}


class Rejilla:
    """Rejilla de N notas por octava. Cada nota: posición en cents (0..1200), estado y ajuste fino."""

    def __init__(self, n=12, raiz=0, ref_hz=440.0):
        self.n = n
        self.raiz = raiz          # índice de la raíz dentro de la rejilla
        self.ref_hz = ref_hz      # La de referencia (220 a 880 Hz)
        self.paso = 1200.0 / n
        self.estados = [ACTIVA] * n
        self.cents = [0.0] * n    # ajuste fino por nota, admite decimales

    # --- construcción ---
    @classmethod
    def desde_escala_12(cls, raiz, tipo, ref_hz=440.0):
        r = cls(12, raiz, ref_hz)
        notas = {(raiz + i) % 12 for i in ESCALAS_12[tipo]}
        r.estados = [ACTIVA if i in notas else QUITADA for i in range(12)]
        return r

    @classmethod
    def justa_mayor(cls, raiz, ref_hz=440.0):
        r = cls.desde_escala_12(raiz, "mayor", ref_hz)
        for grado, c in JUSTA_MAYOR_CENTS.items():
            r.cents[(raiz + grado) % 12] = c
        return r

    @classmethod
    def cuartos_de_tono(cls, raiz_12, grados_24, ref_hz=440.0):
        """Rejilla de 24 notas (cuartos de tono), p. ej. para maqam. grados_24 desde la raíz."""
        r = cls(24, raiz_12 * 2, ref_hz)
        notas = {(r.raiz + g) % 24 for g in grados_24}
        r.estados = [ACTIVA if i in notas else QUITADA for i in range(24)]
        return r

    # --- conversión ---
    def hz_a_cents(self, hz):
        """Cents absolutos con Do = 0 en cada octava, usando la referencia de La."""
        midi = 69 + 12 * math.log2(hz / self.ref_hz)
        return midi * 100.0

    def posicion(self, idx_abs):
        """Cents absolutos de la nota idx_abs (índice que cruza octavas)."""
        i = idx_abs % self.n
        return idx_abs * self.paso + self.cents[i]

    # --- la regla ---
    def destino(self, cents_cantados, rango=(3600, 8400)):
        """Devuelve (cents destino o None, motivo)."""
        if not (rango[0] <= cents_cantados <= rango[1]):
            return None, "fuera del rango de detección"
        base = int(round(cents_cantados / self.paso))
        candidatos = range(base - self.n, base + self.n + 1)
        cercana = min(candidatos, key=lambda k: abs(self.posicion(k) - cents_cantados))
        estado = self.estados[cercana % self.n]
        legales = [k for k in candidatos if self.estados[k % self.n] in LEGALES]
        if not legales:
            return None, "no hay notas legales"
        if estado == LIBRE:
            return None, "nota libre: no se corrige"
        if estado == ACTIVA:
            return self.posicion(cercana), "corrige a la nota cantada"
        if estado in (QUITADA_ARRIBA, QUITADA_ABAJO):
            p = self.posicion(cercana)
            lado = [k for k in legales if (self.posicion(k) > p if estado == QUITADA_ARRIBA else self.posicion(k) < p)]
            if lado:   # si no hay legal en esa dirección, se comporta como quitada normal
                k = min(lado, key=lambda k: abs(self.posicion(k) - p))
                return self.posicion(k), "quitada: " + ("sube" if estado == QUITADA_ARRIBA else "baja") + " a la legal más cercana"
        # QUITADA: la legal más cercana; si es libre, igual se corrige hacia ella (regla del manual)
        k = min(legales, key=lambda k: abs(self.posicion(k) - cents_cantados))
        return self.posicion(k), "quitada: va a la legal más cercana"


def nombre(cents, n=12):
    return NOMBRES_12[int(round(cents / 100.0)) % 12] if n == 12 else f"grado {int(round(cents / (1200 / n))) % n}"


if __name__ == "__main__":
    ok = 0
    # 1) Ejemplo exacto del manual: Re libre (bypass); cantan unos cents arriba de un Do# quitado -> va a Re
    r = Rejilla.desde_escala_12(2, "mayor")            # Re mayor: Re Mi Fa# Sol La Si Do#
    r.estados[1] = QUITADA                              # Do# quitada
    r.estados[2] = LIBRE                                # Re libre
    d, m = r.destino(6100 + 8)                          # Do#4 + 8 cents
    assert d is not None and round(d / 100) % 12 == 2, (d, m); ok += 1
    # 2) Cantando cerca de Re (libre): no se corrige
    assert r.destino(6200 - 20)[0] is None; ok += 1
    # 3) Quitada hacia arriba y hacia abajo
    r2 = Rejilla.desde_escala_12(0, "mayor")            # Do mayor
    r2.estados[1] = QUITADA_ARRIBA                      # Do# -> sube a Re
    assert round(r2.destino(6100)[0] / 100) % 12 == 2; ok += 1
    r2.estados[1] = QUITADA_ABAJO                       # Do# -> baja a Do
    assert round(r2.destino(6100)[0] / 100) % 12 == 0; ok += 1
    # 4) Afinación justa: la tercera de Do mayor queda 13.7 cents más baja
    rj = Rejilla.justa_mayor(0)
    d, _ = rj.destino(6400 + 5)
    assert abs((d - 6400) - (-13.7)) < 0.01; ok += 1
    # 5) Cuartos de tono: maqam Rast sobre Do (Do Re Mi-media-bemol Fa Sol La Si-media-bemol)
    rast = Rejilla.cuartos_de_tono(0, [0, 4, 7, 10, 14, 18, 21])
    d, _ = rast.destino(6350 + 6)                       # cantan cerca de Mi media bemol
    assert abs(d - 6350) < 0.01; ok += 1
    # 6) Referencia distinta: con La = 432 Hz, 432 Hz es exactamente La
    r432 = Rejilla.desde_escala_12(9, "menor_natural", ref_hz=432.0)
    assert abs(r432.hz_a_cents(432.0) - 6900) < 1e-6; ok += 1
    # 7) Caso límite: todas quitadas hacia arriba salvo una nota debajo: no debe fallar
    rl = Rejilla.desde_escala_12(0, "cromatica")
    rl.estados = [QUITADA_ARRIBA] * 12; rl.estados[0] = ACTIVA
    d, _ = rl.destino(6000 + 30)
    assert d is not None; ok += 1
    print(f"{ok} pruebas OK")
