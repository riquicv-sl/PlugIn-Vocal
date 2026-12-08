# Módulo COROS: especificación

Base: el manual de Waves Harmony (armonías en tiempo real, hasta 8 voces) más lo que ya estaba en el plan: dobles naturales (Revoice), coristas que siguen la voz (Nectar Backer) y coros con timbres distintos por IA (Controlla Choir Studio). Uso propio; nombres y textos propios.

## 0. Regla de oro: una sola escala para todo

COROS usa la **misma rejilla de escala que AFINAR** (raíz, tipo, cinco estados por nota, cents). Así el afinador y las armonías nunca discrepan: una nota quitada en AFINAR tampoco aparece en el coro. Waves Harmony tiene su propio editor de escala con solo tres estados (legal, sube, baja); el nuestro hereda los cinco.

## 1. Tres formas de crear armonías (como Harmony)

| forma | cómo | para qué |
| --- | --- | --- |
| **Automática desde la voz** | el generador detecta las notas cantadas y un mapa de acordes las convierte en armonías | rápido, sin teclado |
| **MIDI en tiempo real** | tocas el acorde y la voz lo canta | escenario y composición rápida |
| **Manual en el gráfico** | colocas voces fijas en un plano (horizontal = paneo, vertical = nivel) | control total, arreglos exactos |

**Generador de notas:** nota mínima (Do0 a Do2), tolerancia en cents (50 a 200) y en tiempo (1 a 1000 ms, o sincronizada al tempo). Una nota nueva solo nace si el tono se aleja más de la tolerancia durante más del tiempo fijado; así un vibrato o un adorno no disparan acordes falsos.

## 2. Cada voz (hasta 8 en tiempo real)

| control | rango | nota |
| --- | --- | --- |
| Encendido, solo, borrar | | |
| **Modo de intervalo** | Diatónico (grados de la escala) o Cromático (semitonos) o Nota fija | lo diatónico es nuestro aporte, ver sección 3 |
| Intervalo | ±24 semitonos o ±14 grados | |
| Fino | ±50 cents | después de la corrección |
| Corrección a la escala | encendida o apagada | usa la rejilla compartida |
| Formante | ±12 semitonos | voz más grave o más aguda de color |
| Retardo | 1 a 1000 ms o sincronizado | |
| Realimentación | 0 a 100% | ecos |
| Filtro | pasa bajos, altos o banda, 20 Hz a 20 kHz | |
| Paneo y nivel | -100 a +100; -inf a +6 dB | también arrastrando en el gráfico |
| **Timbre (nuestro)** | sin cambio, voz clonada con permiso, o voz diseñada | con timbre IA la voz se renderiza |
| **Humanizar (nuestro)** | desfase de tiempo y deriva de tono aleatorios | para que no suene a robot |
| **Rango vocal (nuestro)** | S, A, T, B o a medida | si la armonía sale del rango, se invierte de octava |

Selección múltiple: varias voces se mueven juntas conservando sus diferencias.

## 3. Lo que va más allá de Harmony

- **Intervalo diatónico real:** "tercera arriba" calcula 3 o 4 semitonos según el grado de la escala, en vez de un número fijo de semitonos corregido después. Ejemplo en Re mayor: sobre Re da Fa#, sobre Mi da Sol.
- **Seguir acordes:** con pista de acordes o MIDI, las voces eligen notas del acorde del compás.
- **Conducción de voces:** al cambiar de acorde, cada voz va a la nota más cercana para que el coro suene cantado, no saltado.
- **Rangos SATB:** cada voz se mantiene en la tesitura de su cuerda.
- **Dos niveles de calidad:** hasta 8 voces en tiempo real (pitch shift con formante) y hasta 32 voces con timbres IA distintos en render, para coros grandes.
- **Dobles naturales:** cada doble con su propio pequeño desfase de tiempo y afinación, como una persona cantando dos veces.

## 4. Mapas de acordes y notas

- **Mapas de acordes:** una nota entrante dispara hasta 8 notas. Presets de acordes (tríadas, séptimas, voicings) y de armonías (intervalos fijos para toda nota), con nombres propios.
- **Editor de mapa:** asignar notas a cada tecla, velocidad por nota disparada, modo **Spread** (las notas siguen la octava de la nota entrante) o **Fold** (suenan siempre donde se fijaron).
- **Bloquear tonalidad:** cambiar de preset no cambia la escala de la sesión.

## 5. Instantáneas

Hasta 32 instantáneas de arreglos de voces, recuperables con clic, MIDI o automatización del DAW. Útil para cambiar de arreglo entre estrofa y coro.

## 6. Global y mezcla

- **Global:** glide (transición entre notas, 1 a 1000 ms o sincronizado), corrección de formante 0 a 100%, transposición y formante globales ±12, ancho estéreo.
- **Voz original:** corrección Natural, Dura, a las Notas (efecto de afinación dura a la armonía) o Apagada; niveles de original, armonías y salida.

## 7. Moduladores

4 LFO o secuenciador, 2 envolventes ADSR, seguidor de amplitud de la voz, seguidor de tono de la voz, repartidor (da a cada nota un valor distinto, por ejemplo paneos abiertos automáticos) y controladores MIDI (velocidad, rueda de modulación, aftertouch). Hasta 4 moduladores por control; marcadores fantasma muestran el movimiento en el gráfico.

## 8. Modelo de datos

```
ChoirSetup     scale_ref (la rejilla compartida), source_correction (natural|dura|notas|off),
               source_db, harmony_db, output_db, glide_ms, formant_correction_pct, global_pitch, global_formant, spread
ChoirVoice     on, solo, mode (diatonico|cromatico|fija), interval, fine_cents, correct, formant,
               delay, feedback, filter (tipo, corte), pan, level_db, timbre_voice_id, humanize, range
NoteGenerator  on, min_note, tol_cents, tol_ms (o sincronizado)
ChordMap       name, entries {nota: [hasta 8 notas, velocidad]}, mode (spread|fold)
Snapshot       index (1..32), voices[]
Modulator      kind (lfo|seq|adsr|amp|pitch|spread|midi_cc), params, assignments [{control, depth}]
```

## 9. Pruebas

La referencia `coros_armonia.py` pasa 9 pruebas: el vibrato no crea notas falsas, las terceras y quintas diatónicas son correctas (incluida la quinta disminuida sobre la sensible), las notas fuera de escala se cuantizan con la regla del afinador, y los mapas funcionan en Spread y Fold.
