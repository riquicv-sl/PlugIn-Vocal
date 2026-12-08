# Recon map: Synchro Arts (plugins de escritorio: VocAlign, RePitch, Revoice Pro)

Alcance propuesto: las tres funciones de edición vocal (alinear tiempo y afinación entre tomas, corrección de afinación tipo editor de notas, dobles naturales), llevadas a herramientas web dentro del clon.
Para: uso propio de Alex (dobles y coros de Wave Riders, producción en el IAVQ)
Fecha: 2026-11-21

Nota de método: Synchro Arts no es una app web sino plugins (AU/VST/AAX con ARA2) con licencia iLok. El mapa recoge funciones y UX desde el sitio y la tabla comparativa; las "pantallas" son ventanas del plugin. Sin capturas propias.

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | marketing site | https://www.synchroarts.com/ | tres líneas: Align, Tune, Align+tune+double |
| 2 | comparativa de productos | https://www.synchroarts.com/compare-products | lista completa de funciones por edición y precios |
| 3 | VocAlign | https://www.synchroarts.com/vocalign | producto estrella, versión 7 |
| 4 | RePitch | https://www.synchroarts.com/repitch | editor de afinación |
| 5 | Revoice Pro 5 | https://www.synchroarts.com/revoice-pro-5 | suite completa con Natural Doubler |
| 6 | manuales | https://www.synchroarts.com/downloads-and-manuals | fuente pendiente de más valor: estados y ajustes |
| 7 | soporte | https://synchroarts.zendesk.com/hc/en-us | pendiente |

## Core loop

Elegir una toma guía y una o varias tomas a corregir (dobles, armonías), y que el programa iguale tiempo y afinación a la guía sin artefactos, respetando zonas protegidas.

## Screens (ventanas del plugin)

| ID | screen | how to reach | purpose | key components | states seen |
| --- | --- | --- | --- | --- | --- |
| A01 | VocAlign: vista multipista | abrir plugin/ARA | asignar guía y dobles por pista, ver energía | lista de pistas con rol (guía/dub), waveforms superpuestas, análisis visual de energía | vacío, analizado, procesado (conf. alta, captura) |
| A02 | VocAlign: panel de ajustes | lateral derecho | controlar el ajuste | Tightness, Pitch Match, formantes, transposición | filled |
| A03 | VocAlign: sync points y zonas protegidas | sobre la waveform | forzar puntos de sincronía y excluir zonas | marcadores arrastrables, rangos sombreados | inferido |
| R01 | RePitch: editor de notas | abrir plugin/ARA | corregir afinación nota por nota | notas como blobs sobre curva de pitch, escala/tonalidad, rejilla | filled (captura: F menor armónica) |
| R02 | RePitch: herramientas | barra superior | editar | Draw, Shaper, Split, Warp Points, Center Notes, Smooth Join, macros de afinación | inferido |
| R03 | RePitch: multipista | toggle | editar varias pistas a la vez | pistas apiladas, selección múltiple | inferido |
| V01 | Revoice Pro: proceso | app/ARA | combinar alinear, afinar y doblar | grupos de proceso, guía/dub flexible | inferido |
| V02 | Revoice Pro: Natural Doubler | proceso | crear dobles creíbles desde una sola toma | cantidad de dobles, variación de tiempo y pitch | inferido |
| X01 | Cuenta y licencias | app.synchroarts.com | activar con iLok, descargas | lista de plugins, activaciones | inferido |

## Flows

```
F01 Ajustar dobles a la voz principal
    A01 (marcar guía + dubs) -> analizar -> A02 (tightness, pitch match) -> procesar -> comparar
    happy path clicks: ~5
    edge: el doble tiene una palabra extra, respiraciones, consonantes largas (zonas protegidas)

F02 Afinar una voz principal
    R01 -> elegir escala -> macro de afinación global -> retocar notas sueltas (R02) -> render
    edge: vibrato que no se debe aplanar, notas de paso, deslizamientos

F03 Doble natural desde una sola toma
    V01 -> V02 (cantidad y variación) -> render
```

## Components

| component | variants | states | used on |
| --- | --- | --- | --- |
| Waveform superpuesta | guía, dub, resultado | seleccionada, procesada | A01, V01 |
| Curva de pitch con notas | nota, curva fina, rejilla de escala | seleccionada, editada, centrada | R01, R03 |
| Marcador de sync point | n/a | arrastrando | A03 |
| Rango protegido | n/a | activo | A03 |
| Perilla/slider | tightness, pitch match, formante, transposición | default, automatizado | A02, R02 |
| Selector de rol de pista | guía, dub, ignorar | n/a | A01, V01 |
| Herramientas de edición | draw, shaper, split, warp, center | activa | R02 |

## Inferred data model

```
Session        id, tracks[], sample_rate
Track          id, session_id, asset_id, role (guide|dub|ignore), group_id
               evidence: "flexible guide and dub assignment", multipista
               confidence: high
PitchAnalysis  track_id, f0_curve[], notes[] (inicio, fin, pitch_medio, deriva, vibrato)
               evidence: editor de notas, Center Notes, SmartPitch
               confidence: high
TimeMap        dub_track_id, guide_track_id, warp_points[] (t_origen, t_destino), tightness
               evidence: Match Timing, Warp Points
               confidence: medium
SyncPoint      time_map_id, t_guide, t_dub
ProtectedArea  track_id, start, end
ProcessGroup   id, tracks[], settings (json: tightness, pitch_match, formant, transpose)
               confidence: medium
```

## Feature matrix

Ver `features.csv`. Must: 8, should: 8, could: 4, skip: 4.

## Out of scope

- El formato plugin con ARA2 y la licencia iLok: se puede construir un plugin propio en el futuro, pero el clon empieza como herramienta web.
- SynchroLink (protocolo propio entre sus plugins).
- Los paquetes de LANDR incluidos en las suscripciones (mastering, samples, distribución, cursos).
- La marca y los nombres VocAlign, RePitch, Revoice.

## Size

Pantallas 9, flujos 3, entidades 7.
Partes difíciles: (1) alineación de tiempo sin artefactos (DTW sobre rasgos vocales y time-stretch de alta calidad), (2) edición de afinación nota por nota con un buen vocoder de fase o modelo neural, (3) un editor visual de notas que se sienta preciso en el navegador.
Tamaño: L. A diferencia de las otras dos, aquí casi no hay IA generativa: es DSP clásico más una interfaz exigente, y es lo que más valor práctico le da al clon para producir dobles y coros.
