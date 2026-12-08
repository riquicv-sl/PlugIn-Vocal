# Recon map: ElevenLabs (web)

Alcance propuesto: la parte de audio creativo (ElevenCreative): texto a voz, cambiador de voz, aislador de voz, clonación y diseño de voces, música, efectos de sonido, transcripción y doblaje.
Fuera del alcance a propósito: ElevenAgents (agentes de atención al cliente), imagen y video, Ads Engine. Son otro producto y no sirven a un estudio de música.
Para: uso propio de Alex, como módulos que se suman al clon de Controlla
Fecha: 2026-11-21

Nota de método: solo fuentes públicas (sitio, precios publicados, docs de la API). Sin capturas propias; `screens/` vacía.

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | marketing site | https://elevenlabs.io/ | mapa de productos, línea de tiempo de modelos, menú completo |
| 2 | API docs | https://elevenlabs.io/docs/overview/intro | modelo de datos casi gratis: voces, modelos, música con composition plan |
| 3 | help center | https://elevenlabs.io/docs/help-center/help-center-directory | ajustes y estados (p. ej. fine-tuning de clones profesionales) |
| 4 | pricing | https://elevenlabs.io/pricing | planes por créditos |
| 5 | análisis de precios 2026 | https://bigvu.tv/blog/elevenlabs-pricing-2026-plan-worth/ | cifras por plan a noviembre de 2026 |
| 6 | voice library | https://elevenlabs.io/app/voice-library | filtros por caso de uso (narración, publicidad, personajes) |

## Core loop

Escribir o subir audio, elegir una voz (de librería, clonada o diseñada por prompt), generar y descargar o editar en Studio.

## Screens

| ID | screen | route / how to reach | purpose | key components | states seen |
| --- | --- | --- | --- | --- | --- |
| E01 | Inicio de la app | /app | hub de herramientas y créditos | tarjetas de herramienta, medidor de créditos | inferido |
| E02 | Texto a voz | /app/speech-synthesis | generar voz desde texto con etiquetas de emoción ([whispers], [sarcastically]) | editor de texto, selector de voz, selector de modelo, ajustes (estabilidad, estilo), idioma | filled (conf. alta) |
| E03 | Cambiador de voz | /voice-changer | cambiar la voz de una grabación hablada o cantada | uploader/grabadora, selector de voz, ajustes | inferido |
| E04 | Aislador de voz | /voice-isolator | quitar ruido y fondo de una voz | uploader, A/B | inferido |
| E05 | Librería de voces | /app/voice-library | buscar 17 500+ voces | buscador, filtros por caso de uso/idioma/género, preview, "agregar a mis voces" | filled (conf. alta) |
| E06 | Mis voces | /app/voice-lab | gestionar voces propias | lista, estado de fine-tuning, menú de acciones | filled, entrenando (conf. alta, help center) |
| E07 | Clonación instantánea | Mis voces > agregar | voz desde una muestra corta | uploader, casilla de consentimiento | inferido |
| E08 | Clonación profesional | Mis voces > agregar | voz entrenada con mucho audio y verificación | uploader múltiple, verificación de identidad por voz, progreso | entrenando, listo, notificación (conf. alta) |
| E09 | Diseño de voz | /voice-design | crear una voz desde una descripción de texto | prompt, 3 previews, guardar | inferido |
| E10 | Música | /music | canción desde prompt, con o sin voz, por secciones | prompt, duración, plan de composición editable por secciones, letra | inferido (API confirma "composition plan") |
| E11 | Efectos de sonido | /sound-effects | SFX desde texto o librería | prompt, duración, librería buscable | inferido |
| E12 | Speech to Text (Scribe) | /speech-to-text | transcribir con diarización y marcas de tiempo por carácter | uploader, transcripción editable, exportar SRT | conf. media |
| E13 | Doblaje | /dubbing | traducir un audio o video conservando la interpretación | uploader, idiomas destino, editor por segmentos | inferido |
| E14 | Studio | /studio | editor de proyectos largos (audiolibro, podcast) con línea de tiempo | capítulos, párrafos con voz asignada, timeline multipista | conf. media (capturas del sitio) |
| E15 | Historial | /app/history | generaciones anteriores | lista, reproducir, descargar, regenerar | inferido |
| E16 | Precios y suscripción | /pricing | planes y créditos | tabla, toggle anual | filled |
| E17 | API keys | /app/developers/api-keys | uso programático | lista de claves, crear | inferido |

## Flows

```
F01 Locución desde texto
    E01 -> E02 (texto + voz + modelo) -> generar -> E15/descarga
    happy path clicks: ~4
    edge: texto largo (pasar a Studio), sin créditos, idioma no soportado por el modelo

F02 Clonar mi voz (profesional)
    E06 -> E08 (subir audio) -> verificar que soy yo -> entrenamiento -> aviso por app y correo
    edge: verificación fallida, audio insuficiente, voz ajena

F03 Cambiar mi voz grabada a otra
    E03 (grabar/subir) -> voz -> generar -> A/B -> descargar
    happy path clicks: ~4

F04 Limpiar una toma ruidosa
    E04 (subir) -> procesar -> A/B -> descargar

F05 Canción desde prompt
    E10 (prompt) -> plan de composición por secciones -> editar secciones/letra -> generar -> descargar
    edge: pedir el estilo de un artista con nombre (bloqueado), duración máxima

F06 Transcribir con tiempos
    E12 (subir) -> transcripción -> corregir -> exportar SRT/JSON con tiempos

F07 Doblar a otro idioma
    E13 (subir) -> idiomas -> editor por segmentos -> exportar
```

## Components

| component | variants | states | used on |
| --- | --- | --- | --- |
| Editor de texto con etiquetas | texto plano, etiquetas de emoción en corchetes | vacío, escribiendo, generando | E02, E14 |
| Voice picker | dropdown con preview, modal de librería | default, reproduciendo, bloqueado por plan | E02, E03, E13, E14 |
| Selector de modelo | Flash, Multilingual, v4 | default | E02, E14 |
| Sliders de voz | estabilidad, similitud, estilo, velocidad | default | E02, E03 |
| Plan de composición | lista de secciones con estilos y letra | editable | E10 |
| Transcript editor | palabras con tiempo, hablantes | editable | E12, E13 |
| Timeline multipista | pistas por voz, clips | reproduciendo, editando | E14 |
| Audio player A/B | simple, comparación | cargando, reproduciendo | todas |
| Credit meter | barra | normal, bajo, agotado | todas |
| Toast de trabajo | progreso, listo, error | n/a | E08, E13 |

## Inferred data model

```
Voice          voice_id, owner_id (null si es de librería), category (premade|cloned|professional|generated),
               name, labels (accent, age, gender, use_case), language, preview_url,
               fine_tuning_state (por modelo), sharing
               evidence: API pública de voces, E05, E06, help center
               confidence: high

Model          model_id (eleven_v4, flash, multilingual, ...), languages, can_do_tts, can_do_sts
               evidence: API y línea de tiempo del sitio
               confidence: high

Generation     id, user_id, tool (tts|sts|isolate|music|sfx|stt|dub), voice_id, model_id,
               input (texto o asset), settings (json), output_asset_id, character_count, credits
               evidence: historial, código de ejemplo convert()
               confidence: high

CompositionPlan id, prompt, length_ms, sections[] (estilos, letra, duración)
               evidence: client.music.compositionPlan.create en el sitio
               confidence: high

Transcript     id, asset_id, words[] (texto, inicio, fin, hablante)
               evidence: "character level timestamps", diarización
               confidence: high

DubProject     id, source_asset_id, target_languages[], segments[]
               confidence: medium

StudioProject  id, chapters[] -> blocks[] (texto, voice_id)
               confidence: medium
```

Relaciones: User 1-n Voice, User 1-n Generation, Voice n-1 Model (fine-tuning por modelo), Generation 0-1 CompositionPlan, Asset 1-n Transcript.

## Feature matrix

Ver `features.csv`. Must: 8, should: 8, could: 6, skip: 6.

## Out of scope

- ElevenAgents completo (telefonía, WhatsApp, analítica de soporte), imagen y video, Ads Engine: otro producto.
- Iconic Marketplace y voces de famosos: licencias de imagen y voz de terceros.
- La librería de 17 500+ voces de la comunidad y sus pagos a creadores.
- Sus modelos propios (v4, Scribe, Music v2) y sus acuerdos con sellos: se sustituyen por modelos abiertos, con calidad menor esperable en TTS expresivo y en música.
- Moderación y procedencia a escala (marcas de agua): para uso propio basta con registrar consentimiento.

## Size

Pantallas 17, flujos 7, entidades 7.
Partes difíciles: (1) TTS expresivo multilingüe de calidad comparable, (2) generación de música con plan por secciones, (3) doblaje que conserve la interpretación.
Tamaño: XL entero. Las piezas que suman a tu clon de Controlla son pequeñas a medianas: aislador de voz, cambiador de voz (ya lo tienes en el swap), transcripción con tiempos y diseño de voz por prompt.
