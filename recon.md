# Recon map: Controlla Voice (web)

Alcance: la plataforma completa (swap de voz y clonación, coros, voz a instrumento, separador de stems y utilidades)
Para: uso propio de Alex (producción, IAVQ, Wave Riders); sin venta a terceros por ahora
Fecha: 2026-11-21

Nota de método: la app es una SPA que no muestra contenido sin JavaScript y no hay cuenta del usuario conectada, así que este mapa sale solo de fuentes públicas. Pantallas y estados están inferidos de reseñas, capturas publicadas y tutoriales; la confianza se marca en cada caso. `screens/` está vacía: llenarla con capturas propias si Alex abre una cuenta gratuita (revisar antes los términos de uso de Controlla sobre productos competidores).

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | marketing site / oferta | https://voice.controlla.xyz/black-friday | solo metadatos: voces icónicas y ficticias, coros, instrumentos, afinación |
| 2 | reseña detallada (precios, créditos, herramientas) | https://www.aimusicpreneur.com/ai-tools/controlla/ | la fuente más completa; precios por plan, costo en créditos por herramienta |
| 3 | pricing (ruta en la app) | https://voice.controlla.xyz/app/upgrade | citada en la fuente 2; no leída directamente |
| 4 | tutorial swap sobre canciones de Suno | https://recapio.com/digest/suno-ai-voice-swap-make-suno-songs-with-your-voice-by-controlla-voice | flujo clonar + swap, slider de acento, modo "full song with music" |
| 5 | directorio de herramientas | https://www.toolmage.com/en/tool/controlla-voice/ | stem splitter, multilenguaje, API en plan Professional |
| 6 | directorio de herramientas | https://www.bestaitools.com/tool/controlla-voice | tres funciones núcleo; modelos privados con opción de compartir |
| 7 | comparativa de coros | https://www.audiocipher.com/post/ai-choir-generator | entrenamiento de modelo estudio 1 a 3 por mes según plan |
| 8 | reseñas de usuarios | https://nz.trustpilot.com/review/voice.controlla.xyz | quejas: el prompt ignora género y estilo pedidos; elogios: coros por capas |

Fuentes pendientes (valor alto): centro de ayuda oficial, changelog, video de recorrido completo de la UI, documentación de la API Professional.

## Core loop

Subir una toma vocal seca, elegir una voz (propia, de librería o mezcla) y una herramienta, y descargar un stem WAV 24 bit / 48 kHz listo para el DAW.

## Screens

| ID | screen | route / how to reach | purpose | key components | states seen |
| --- | --- | --- | --- | --- | --- |
| S01 | Landing y ofertas | /, /black-friday | vender, reproducir demos "Sing Anything" | hero, reproductor de demo, CTA | filled (conf. alta) |
| S02 | Registro / login | CTA desde S01 | cuenta gratuita sin tarjeta | formulario, OAuth | sin datos (inferido) |
| S03 | Inicio de la app | /app | elegir herramienta, ver créditos | tarjetas de herramienta, contador de créditos, nav lateral | inferido |
| S04 | Swap Voice | desde S03 | convertir una voz o canción a otra voz | uploader, selector de voz, modo "solo voz / canción completa con música", ajustes avanzados (acento, transposición) | filled, procesando (conf. media) |
| S05 | Librería de voces | selector en S04, S09, S11 | explorar ~661 voces licenciadas | grilla de tarjetas, filtros, preview de audio, badge premium | filled, bloqueado por plan |
| S06 | Clon instantáneo | Mis voces > crear | modelo desde ~15 s de audio | uploader o grabadora, nombre | procesando, listo (conf. media) |
| S07 | Clon de estudio | Mis voces > crear | modelo entrenado con ~10 min de voz | uploader múltiple, grabadora, checklist de calidad, estado de entrenamiento | en cola, entrenando, listo, error; bloqueado en plan Basic |
| S08 | Blend Voice | Mis voces | mezclar voz propia con una de librería | dos selectores, slider de proporción, preview | inferido |
| S09 | Choir Studio (BETA) | desde S03 | arreglo SATB de hasta 32 voces desde una toma | selector de voces por cuerda, cantidad de voces, costo estimado en créditos | procesando, listo (conf. media) |
| S10 | Choir Sampler | desde S03 | coros cortos tipo sample | prompt/estilo, generar | inferido (citado en plan gratuito) |
| S11 | Voz a instrumento | desde S03 | voz tarareada a saxo, cuerdas, piano, synth | uploader, selector de instrumento | inferido |
| S12 | Swap Lyrics (BETA) | desde S03 | cambiar la letra conservando melodía e interpretación | uploader, editor de letra original/nueva | inferido |
| S13 | Separador de stems | desde S03 | aislar voz principal, coros, bombo, caja, etc. | uploader, casillas de stems, lista de resultados | conf. media |
| S14 | Utilidades gratis | desde S03 | Song to MIDI, Key & BPM, transcriptor de letras | uploader, resultado (MIDI, tonalidad, BPM, texto) | inferido |
| S15 | Generador de canciones | desde S03 | prompt de texto a 2 canciones | prompt, estilo, voz, letra | conf. media (quejas en Trustpilot) |
| S16 | Resultado de trabajo | al terminar cualquier herramienta | escuchar, comparar y descargar | reproductor A/B, descarga WAV, re-render | listo, error |
| S17 | Mis archivos / historial | nav lateral | ver trabajos y stems anteriores | tabla o lista, filtros por herramienta | vacío, lleno (inferido) |
| S18 | Upgrade / precios | /app/upgrade | elegir plan, mensual/anual | tabla de planes, toggle anual | filled |
| S19 | Cuenta y créditos | nav | saldo, consumo, suscripción | medidor de créditos, historial | inferido |

## Flows

```
F01 Crear mi voz (clon instantáneo)
    S03 -> S06 (subir/grabar 15 s) -> procesar -> voz en Mis voces
    happy path clicks: ~4
    edge: audio con ruido o reverb, menos de 15 s, voz ajena (sin consentimiento)

F02 Crear mi voz (clon de estudio)
    S03 -> S07 (subir ~10 min) -> checklist -> cola de entrenamiento -> aviso de listo
    happy path clicks: ~6 + espera larga
    edge: plan sin cupo de entrenamiento, archivos con música, fallo de entrenamiento

F03 Cambiar la voz de una canción (swap)
    S03 -> S04 (subir) -> S05 (elegir voz) -> modo + avanzados -> S16 -> descargar
    happy path clicks: ~6
    edge: canción con mezcla densa, sin créditos, archivo muy largo, idioma distinto

F04 Coro desde una toma
    S03 -> S09 (subir) -> voces por cuerda + cantidad -> costo estimado -> S16
    happy path clicks: ~6
    edge: créditos insuficientes (1 crédito/seg por voz), toma desafinada

F05 Línea de vientos tarareada
    S03 -> S11 (subir/grabar) -> instrumento -> S16
    happy path clicks: ~4
    edge: tarareo polifónico o con respiraciones, notas fuera del registro del instrumento

F06 Cambiar letra sin regrabar
    S03 -> S12 (subir) -> transcribir -> editar letra -> S16
    edge: más sílabas que notas, otro idioma

F07 Separar stems
    S03 -> S13 (subir) -> elegir stems -> S16 (lista de stems) -> descargar
    happy path clicks: ~4

F08 Analizar una canción (gratis)
    S03 -> S14 -> resultado: MIDI, tonalidad/BPM, letra
    happy path clicks: ~3

F09 Pasar a plan pago
    contador de créditos en 0 o función bloqueada -> S18 -> pago -> S19
```

## Components

| component | variants | states | used on |
| --- | --- | --- | --- |
| Button | primary, secondary, ghost | default, hover, disabled, loading | todas |
| Audio uploader | arrastrar, explorar, grabar desde micrófono | vacío, subiendo, listo, formato inválido | S04, S06, S07, S09, S11 a S14 |
| Voice card | propia, librería, premium, blend | default, reproduciendo preview, bloqueada | S05, S08 |
| Voice picker | modal o panel con búsqueda y filtros | vacío, filtrado | S04, S09, S11 |
| Audio player | simple, comparación A/B original/resultado, waveform | cargando, reproduciendo, pausa | S01, S05, S16 |
| Slider | proporción de blend, acento, transposición | default, arrastrando | S04, S08 |
| Credit meter | barra, número | normal, bajo, agotado | S03, S19, todas las herramientas |
| Cost estimate | inline antes de procesar | normal, excede saldo | S04, S09, S13 |
| Job status | barra de progreso, cola, toast | en cola, procesando, listo, error | S06, S07, S16 |
| Badge | BETA, Premium, Free | n/a | S03, S05, S09, S12 |
| Plan table | mensual/anual | plan actual, destacado | S18 |
| Nav lateral | escritorio, móvil | activo | app completa |

## Inferred data model

```
User           id, email, name, plan_id, created_at
               evidence: registro gratuito sin tarjeta (S02)
               confidence: high

Subscription   id, user_id, plan (free|basic|plus|creator|professional), interval (month|year),
               renews_at, studio_trainings_left
               evidence: tabla de precios (fuente 2), cupo 1 a 3 modelos de estudio/mes (fuente 7)
               confidence: high

CreditLedger   id, user_id, delta, reason (grant|job|refund), job_id, created_at
               evidence: créditos por segundo, 600 créditos únicos en Free
               confidence: medium

VoiceModel     id, owner_id (null si es de librería), kind (instant|studio|library|blend),
               name, language, gender_hint, is_premium, status (queued|training|ready|failed),
               shared_with[]
               evidence: S05 a S08, "modelo privado con opción de compartir" (fuente 6)
               confidence: high

BlendComponent voice_model_id (blend), source_voice_id, weight
               evidence: slider de proporción (fuentes 2 y 4)
               confidence: medium

AudioAsset     id, user_id, filename, duration_s, sample_rate, kind (upload|recording|output)
               confidence: high

Job            id, user_id, tool (swap|choir|instrument|lyrics|stems|midi|keybpm|transcribe|song),
               input_asset_id, voice_model_id, params (json: modo, acento, transposición,
               voces por cuerda, instrumento, letra nueva), status, credits_cost, created_at
               evidence: costo por herramienta y por segundo (fuente 2)
               confidence: medium

Output         id, job_id, asset_id, label (lead, coro_S, coro_A, bombo, midi, ...)
               evidence: descargas como stems separados
               confidence: medium

ChoirPart      job_id, section (S|A|T|B), voice_model_id, count
               confidence: guess
```

Relaciones: User 1-n VoiceModel, User 1-n Job, Job 1-n Output, VoiceModel(blend) 1-n BlendComponent, User 1-1 Subscription, User 1-n CreditLedger.

## Feature matrix

Ver `features.csv`. Must: 13, should: 11, could: 6, skip: 5.

## Out of scope (no se puede o no se debe clonar)

- Voces de artistas reales ("voces icónicas"): imagen y voz ajenas; el clon solo admite voces con consentimiento.
- La librería de 661 voces licenciadas y el catálogo de canciones exclusivas: contenido licenciado por Controlla.
- Sus modelos entrenados y sus datos de entrenamiento: se sustituyen por modelos abiertos.
- Acuerdos con sellos y los logos de su home.
- La base de 300 000 usuarios y la marca.

## Size

Pantallas 19, flujos 9, entidades 9.
Partes difíciles:
1. Motor de conversión de voz con calidad de producción (inferencia en GPU, entrenamiento de modelos por usuario en cola).
2. Choir Studio: armonización SATB coherente con la armonía de la canción y render de hasta 32 voces.
3. Swap Lyrics y canto multilenguaje: necesitan síntesis de canto con letra, no solo conversión de timbre.
Tamaño: XL en conjunto. Para uso propio conviene recortar a L: sin créditos ni pagos, voz propia + swap, stems, utilidades y voz a instrumento primero; coros después; letras/idiomas y generador de canciones al final o fuera.
