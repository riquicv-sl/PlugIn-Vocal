# Módulo AFINAR: especificación

Toma lo central de tres referencias: Antares Auto-Tune (corrección automática y control por nota), Celemony Melodyne (edición nota por nota y macro de corrección) y Waves Tune (editor con piano roll y tiempo real). Para uso propio; nombres y textos propios.

## 1. Rejilla, raíz y escala (prioridad máxima)

- **Rejilla de notas:** por defecto 12 semitonos temperados, pero admite N notas por octava (por ejemplo 24 para cuartos de tono), para escalas microtonales y no occidentales, como el manual de Waves Tune.
- **Raíz:** cualquier nota de la rejilla, con enarmonía correcta según la escala (Re menor muestra Si bemol, no La#).
- **Escalas incluidas:** Cromática, Mayor, Menor natural, armónica y melódica, Dórico, Frigio, Frigio dominante, Lidio, Mixolidio, Locrio, Pentatónica mayor y menor, Blues, Tonos enteros, Disminuida, Mayor en afinación justa, Maqam en cuartos de tono, y escalas propias guardadas (incluidas escalas andinas o de repertorio iberoamericano con sus propios cents).
- **Editar escala:** vista de una sola octava, ampliada, para ajustar cada nota con calma.
- **Afinación por nota:** cents con decimales en cada nota (temperamentos, afinación justa, tendencias del cantante).
- **Referencia:** La = 440 Hz por defecto, de 220 a 880 Hz; conviene fijarla antes del análisis porque cambiarla obliga a reanalizar.
- **Transposición global:** ±12 semitonos (por ejemplo, si la canción se subió de tono después de grabar).
- **Origen de la tonalidad:** detectada (tonalidad de la sesión), manual, aprendida desde MIDI, o recibida de otra instancia del plugin.
- **Rango de detección:** se arrastra sobre el piano (bajo, barítono, tenor, alto, soprano o a medida); afina la detección y evita corregir ruidos.

## 2. Qué notas puede tomar el afinador: cinco estados por nota

| estado | regla | equivale en Waves Tune | en Auto-Tune |
| --- | --- | --- | --- |
| **Activa** | es destino: corrige a esta nota | Legal | On |
| **Quitada** | no es destino: va a la nota legal más cercana | Illegal (más cercana) | Remove |
| **Quitada ↑** | no es destino: sube a la nota legal más cercana por encima | Illegal (arriba) | (no existe) |
| **Quitada ↓** | no es destino: baja a la nota legal más cercana por debajo | Illegal (abajo) | (no existe) |
| **Libre** | es legal, pero si cantas más cerca de ella no se corrige | Bypass | Bypass |

Regla fina de las libres (la del manual): una nota libre no corrige lo que se canta cerca de ella, pero **sí puede recibir** voces que caen en una nota quitada vecina. Ejemplo: Re libre y Do# quitada; si cantan unos cents por encima de Do#, la voz va a Re.

Herramientas rápidas: Volver a la escala, Cromática (todas activas), Todas libres, Quitar fuera de escala; cambio solo en una octava; teclas del piano que suenan la nota de referencia.

## 3. Cómo decide y cómo corrige

**Decidir el destino (segmentación)**
1. Detecta la curva de tono y la divide en notas.
2. **Tolerancia:** la nota destino se mantiene salvo que el cambio dure más que el tiempo de tolerancia o sea más empinado que una pendiente dada; así los desvíos breves no crean notas falsas.
3. **Vibrato:** si se detecta vibrato natural, el destino es el tono promedio del vibrato y no se parte en varias notas.
4. Aplica la regla de estados (sección 2). Consonantes y sibilancias no se tocan.

**Corregir (parámetros, con los valores de partida del manual)**
- **Velocidad** dentro de la nota: 0.1 a 800 ms (inicio 15 ms).
- **Transición entre notas:** 0.1 a 800 ms (inicio 120 ms); bajo = salto cuantizado (efecto), alto = conserva el glissando.
- **Proporción:** 0 a 100% de la corrección aplicada (inicio 100%).
- Más, de Auto-Tune: Humanizar y Flex.

**Vibrato**
- Natural: cantidad 0 a 200% (0 lo aplana, 200 lo duplica) y ataque.
- Sintético: forma (seno, triángulo, cuadrada, sierra arriba y abajo), pre-retardo 0 a 2000 ms, velocidad 1 a 20 Hz, profundidad 0 a 400 cents, ataque 0 a 1000 ms.

**Herramientas de edición:** Nota (mover y recortar), Zoom, Cortar, Unir, Lápiz (dibujar curva), Curva (subir o bajar con interpolación), Línea, Mano. Deshacer de al menos 32 pasos con historial.

**MIDI:** afinar a notas MIDI recibidas (anula la escala mientras suenan) y exportar la corrección a archivo MIDI con pitch bend de ±2 semitonos.

**Mejoras sobre Waves Tune:** sin límite de 10 minutos de análisis (con ARA o análisis por clip), sin depender de ReWire, y la segmentación hecha por IA en el motor cuando esté disponible.

La implementación de referencia, con 7 pruebas (incluido el ejemplo exacto del manual), está en `afinar_escala.py`.

## 4. Discernimiento inteligente (lo que va más allá de las tres)

- **Sugerir notas:** el motor analiza la melodía y la armonía de la pista y propone qué notas activar. Ejemplo: en Re menor, si la pista usa La mayor como dominante, propone activar Do# (sensible).
- **Detectar notas fuera de escala intencionales:** si una nota fuera de escala se repite, dura y está bien afinada, la marca como probablemente intencional y sugiere dejarla **libre** en lugar de corregirla.
- **Modo por acordes (fase posterior):** los destinos siguen el acorde de cada compás, como el reconocimiento de acordes de Melodyne.
- Las sugerencias nunca se aplican solas: aparecen marcadas en el teclado y se aceptan con un clic.

## 5. Dos formas de trabajar

**Automático (tiempo real, como Auto-Tune o Waves Tune Real-Time)**
- Velocidad de corrección (0 ms = efecto robótico; lento = natural)
- Humanizar: corrección más lenta en notas largas, para que las cortas queden afinadas y las largas respiren
- Flex: tolerancia antes de corregir
- Vibrato natural: reducir o aumentar el vibrato original
- Formante y garganta: mantener o cambiar el color al transponer
- Transposición y desafinación global

**Editor (offline, como Melodyne o el modo gráfico)**
- Notas como bloques sobre la curva de pitch; arrastrar cambia el tono con imán a la escala, a semitonos o libre (con Alt se ignora el imán)
- Macro "Corregir": **Centro de tono** (cuánto se acerca cada nota a su destino, 0 a 100%) y **Deriva** (cuánto se endereza la nota por dentro)
- Por nota: modulación (vibrato), deriva, formante, transición entre notas, duración, partir y unir
- Las notas editadas a mano no las toca la macro, salvo que se pida

## 6. MIDI

- Notas destino desde MIDI: tocar o programar la melodía exacta y la voz se afina a esas notas.
- Aprender escala: tocar las notas en el teclado y se activan.
- Parámetros principales asignables a controladores MIDI y automatizables en el DAW.

## 7. Modelo de datos

```
TuningScale   grid_size (12, 24, ...), root, scale_type, reference_hz, global_shift, source (detectada|manual|midi|otra instancia),
              note_states[grid_size] (activa|quitada|arriba|abajo|libre), cents[grid_size] (decimales),
              octave_overrides [{octave, pitch_class, state}], vocal_range (min_midi, max_midi)
TuningAuto    speed_ms, transition_ms, ratio_pct, humanize, flex_cents, tolerance_ms, tolerance_slope, vibrato_segmentation,
              natural_vibrato_pct, synth_vibrato (forma, pre_delay, rate, depth, attack), formant_correction, transpose
NoteEdit      start, end, target_midi, center_pct, drift_pct, modulation_pct, formant, edited_by_hand
Suggestion    pitch_class, kind (activar|dejar_libre), reason, confidence, accepted
```

## 8. Pruebas que debe pasar

- Nota libre nunca corrige lo cantado cerca de ella, pero sí recibe lo que cae en una quitada vecina; nota quitada nunca es destino; arriba y abajo respetan la dirección.
- Cambiar raíz o escala recalcula estados sin perder ajustes manuales hasta que el usuario elija "Volver a la escala".
- Sin temblor entre dos notas al cantar en medio (histéresis).
- Latencia del modo automático bajo ~10 ms.
- Sibilancias intactas.
