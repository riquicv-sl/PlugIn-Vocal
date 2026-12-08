# MEZCLA: carácter de consola (canal y bus)

Base: el manual de Waves NLS, que explica de dónde sale el "sonido de consola", más la investigación de emulación (ver `../investigacion/emulaciones-analogicas.md`). Uso propio; nombres neutros para los caracteres.

## 1. Qué es la no linealidad (lo que hay que modelar)

Según la investigación de Waves con la consola de Spike Stent, el sonido no sale de un solo canal sino de **muchos canales ligeramente distintos sumándose** con el preamp del bus. Las diferencias son de cuatro tipos:

| artefacto | qué es | cómo se modela |
| --- | --- | --- |
| Respuesta en frecuencia | cada circuito realza o recorta un poco algunas zonas (no es el EQ del usuario) | inclinación y caídas leves distintas por canal |
| Armónicos (THD) | distorsión baja, pares e impares, cada armónico más bajo que el anterior | curva de saturación con mezcla par/impar y decaimiento por carácter |
| Recorte | distorsión alta cuando se empuja demasiado el preamp | saturación suave que se vuelve recorte con el drive |
| Ruido | piso de ruido del circuito (consola real: unos 100 dB de rango útil) | ruido muy bajo, apagable |

## 2. Componentes

**Canal** (en cada pista, o dentro del plugin vocal)
- Carácter: Británico clásico, Británico VCA, Americano discreto (y Limpio)
- Drive 0 a +12: más armónicos y menos headroom, con compensación de ganancia para que el nivel no cambie
- Salida ±12 dB
- Grupo (ninguno, 1 a 8)
- Enlace estéreo: **doble mono** (izquierda y derecha son canales distintos, más ancho natural) o **estéreo** (idénticos)
- Mic: simula entrada de micrófono (menos headroom, satura antes)
- Ruido encendido o apagado; bypass

**Bus** (en el master o en un grupo): carácter, drive, trim, grupo, ruido, bypass.

**Variación automática:** cada carácter tiene un banco de **32 variantes de canal**; cada instancia nueva toma una distinta.

**Mejora sobre NLS:** el manual advierte que si se duplica una instancia se copia el mismo modelo. En el nuestro cada instancia nueva recibe una variante propia aunque se duplique, con opción de fijar la variante a mano (para recrear una mezcla exacta).

## 3. Grupos (control remoto de muchas instancias)

Consola de grupos accesible desde cualquier instancia, 8 grupos con nombre (Batería, Voces, Coros...). Por grupo:
- Drive y trim que **se suman** al valor de cada instancia (ejemplo del manual: canal en +8 y grupo en +5 da +13)
- Carácter del grupo: reemplaza el de las instancias, salvo **Individual**, que respeta el de cada una
- Ruido y bypass del grupo, que mandan sobre los de cada instancia
- Automatización desde una sola instancia maestra

Nota técnica: los grupos necesitan que las instancias se hablen entre sí. Funciona dentro del mismo proceso del DAW (memoria compartida); algunos DAW aíslan plugins en procesos separados (por ejemplo, ciertos modos de Bitwig o Logic), y ahí se usa comunicación local entre procesos.

## 4. Cómo se obtienen las 32 variantes

- **Sin hardware:** se diseñan a partir de rangos medidos publicados y del código abierto estudiado, con dispersión pequeña y controlada.
- **Con hardware (ideal):** medir los canales reales de una consola o de varios módulos iguales (barridos y unos minutos de material a distintos niveles) y ajustar los parámetros de cada canal; o entrenar redes pequeñas por canal (ver investigación). Es exactamente lo que hizo Waves al modelar más de 100 canales.

## 5. En el plugin vocal y más allá

En el módulo MEZCLA el carácter aparece como la etapa "Entrada" del channel strip (drive, variación). Como el carácter de consola sirve para cualquier pista, conviene compilarlo también como **plugin aparte** (canal y bus) para usarlo en toda la mezcla: el mismo código, otro producto.

## 6. Pruebas

`consola_nolineal.py` pasa 8 pruebas: más drive da más armónicos sin cambiar el nivel; el Británico clásico tiene más segundo armónico relativo que el VCA; las variantes son estables entre sesiones y distintas entre sí, pero solo levemente; el grupo suma el drive (8 + 5 = 13) y su carácter reemplaza salvo Individual; el ruido queda por debajo de -85 dBFS.
