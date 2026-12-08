# Recon map: Adobe Podcast (web)

Alcance: el producto completo, que es chico: Mejorar la voz (Enhance Speech), Mic Check y Estudio (grabar, transcribir, editar como documento, música, subtítulos y audiogramas).
Para: uso propio de Alex, como módulo de limpieza y edición dentro del mismo clon (junto a Controlla, ElevenLabs y Synchro Arts)
Fecha: 2026-11-21

Nota de método: solo fuentes públicas (sitio en español, guías oficiales, foro oficial de Adobe). Sin capturas propias; `screens/` vacía.

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | marketing site (es) | https://podcast.adobe.com/es | herramientas, funciones Premium, plantillas de Estudio |
| 2 | guía de novedades | https://podcast.adobe.com/en/guides/latest-updates | Enhance v2 con dos sliders, transcripción en 6 idiomas, renombrar hablantes |
| 3 | guía de Enhance Speech | https://podcast.adobe.com/guides/how-enhance-speech-can-improve-your-recording-sound-quality | uso dentro de Estudio como filtro |
| 4 | foro oficial: Enhance v2 | https://community.adobe.com/questions-514/enhance-speech-v2-is-here-1498584 | quejas: slider roto en el lanzamiento, borra risas, pedido de más controles y formatos |
| 5 | foro oficial: actualización v2 | https://community.adobe.com/announcements-513/enhance-speech-v2-update-1498639 | pedido de quitar muletillas en Enhance |
| 6 | guía universitaria | https://eatsupport.tees.ac.uk/staff/knowledgebase/adobe-podcast-overview | recorrido de Mic Check e invitar invitados |
| 7 | planes | https://podcast.adobe.com/es/plans | Premium va dentro de Adobe Firefly Pro |

## Core loop

Subir o grabar voz, aplicar Mejorar la voz con un clic (y ajustar voz y fondo por separado), editar el audio cortando el texto de la transcripción, y descargar.

## Screens

| ID | screen | route / how to reach | purpose | key components | states seen |
| --- | --- | --- | --- | --- | --- |
| P01 | Landing | /es | vender, abrir proyectos de ejemplo | tarjetas de herramienta, plantillas (crímenes reales, clase magistral, moda) | filled |
| P02 | Mejorar la voz | /enhance | limpiar ruido y eco de una grabación | uploader (audio; video en Premium), lote en Premium, slider de voz, slider de fondo, selector v1/v2, A/B, descarga | vacío, procesando, listo (conf. alta) |
| P03 | Mic Check | menú | diagnosticar micrófono antes de grabar | botón "probar micrófono", frase a repetir, informe de resultados, repetir prueba | inicial, grabando, resultados (conf. alta) |
| P04 | Estudio: lista de proyectos | /es/studio | abrir o crear proyectos | tarjetas de proyecto, plantillas | vacío, lleno |
| P05 | Estudio: grabación | dentro del proyecto | grabar solo o con invitados remotos | enlace de invitado, vúmetros, pistas por persona | esperando invitado, grabando, subiendo (conf. media) |
| P06 | Estudio: editor de transcripción | dentro del proyecto | editar audio editando texto | transcripción por hablante, cortar/copiar/pegar, renombrar hablantes, muletillas detectadas | transcribiendo, editable (conf. alta) |
| P07 | Estudio: música y SFX | panel lateral | intro, despedida, fondo, transiciones | librería sin derechos, arrastrar al documento | inferido |
| P08 | Estudio: filtros | panel lateral | Enhance dentro del proyecto | toggle y mismo slider que P02 | conf. alta (guía oficial) |
| P09 | Subtítulos de video | herramienta | subtítulos para redes | uploader de video, temas de subtítulo | inferido |
| P10 | Eliminar música | herramienta | quitar música de un audio o video | uploader, resultado | inferido |
| P11 | Audiograma / audio a video | exportar | convertir audio en video para redes | temas, fondo personalizado (Premium), subtítulos | inferido |
| P12 | Exportar | dentro del proyecto | descargar mezcla, pistas por hablante, texto o PDF | opciones de formato | inferido |
| P13 | Planes | /es/plans | Premium vía Firefly Pro | tabla | filled |

## Flows

```
F01 Limpiar una grabación
    P02 (subir) -> procesar -> ajustar voz y fondo -> A/B -> descargar
    happy path clicks: ~4
    edge: archivo > 1 GB o > 4 h diarias, voz cantada sobre música, risas que el modelo borra

F02 Revisar el micrófono
    P03 -> probar -> leer frase -> resultados -> corregir -> repetir

F03 Grabar con un invitado remoto
    P04 -> nuevo proyecto -> P05 (enviar enlace) -> grabar -> pistas WAV 16 bit 48 kHz por persona
    edge: conexión mala del invitado (graba local y sube después), invitado sin permiso de micrófono

F04 Editar como documento
    P06 -> transcripción -> borrar frases y muletillas en el texto -> P08 filtros -> P07 música -> P12 exportar
    happy path clicks: depende de la edición; exportar ~3

F05 Clip para redes
    P11 o P09 -> elegir tema -> subtítulos -> exportar video
```

## Components

| component | variants | states | used on |
| --- | --- | --- | --- |
| Uploader | audio, video, lote | vacío, subiendo, excede límite | P02, P09, P10 |
| Slider doble de Enhance | voz, fondo | default, ajustando | P02, P08 |
| Toggle de versión del modelo | v1, v2 | n/a | P02 |
| Audio player A/B | original, mejorado | reproduciendo | P02, P10 |
| Transcript editor | bloques por hablante, palabra seleccionable | transcribiendo, editando | P06 |
| Speaker chip | nombre editable | n/a | P06 |
| Vúmetro | por participante | normal, saturando | P03, P05 |
| Tarjeta de proyecto / plantilla | ejemplo, propio | n/a | P01, P04 |
| Panel de librería musical | intros, outros, fondos, transiciones | preview | P07 |
| Tema de subtítulos | varios estilos | n/a | P09, P11 |

## Inferred data model

```
Project        id, owner_id, name, template_id, created_at
               evidence: P04, plantillas
               confidence: high
Participant    id, project_id, name, role (host|guest), invite_token
               evidence: grabación con invitados remotos
               confidence: medium
Track          id, project_id, participant_id, asset_id (WAV 16/48), enhance_on, speech_amount, background_amount
               evidence: pistas WAV individuales, filtros en Estudio
               confidence: high
Transcript     id, project_id, language (es|en|fr|de|it|pt), words[] (texto, inicio, fin, speaker_id, is_filler)
               evidence: transcripción en 6 idiomas con muletillas
               confidence: high
Edit           project_id, ops[] (cortar, pegar, mover) referidas a rangos de palabras
               evidence: "editar como documento"
               confidence: medium
MusicCue       project_id, library_item_id, position, kind (intro|outro|bed|transition)
               confidence: medium
EnhanceJob     id, user_id, asset_id, model_version (v1|v2), speech_amount, background_amount, status
               evidence: P02, límites diarios
               confidence: high
```

Relaciones: Project 1-n Participant, Participant 1-n Track, Project 1-1 Transcript, Project 1-n MusicCue, User 1-n EnhanceJob.

## Feature matrix

Ver `features.csv`. Must: 7, should: 8, could: 5, skip: 3.

## Huecos que dejan los usuarios (para superar al original)

- Enhance v2 borra risas y reacciones; conviene un modo que proteja sonidos no verbales.
- Piden más controles (color de voz, compresión) y elegir formato de descarga; v2 llegó con el slider roto.
- Piden quitar muletillas desde Enhance, no solo desde Estudio.
- Está pensado para voz hablada: no hay modo para voz cantada sobre música, que es justo lo que te sirve en producción.

## Out of scope

- Los modelos de Adobe (Sound Lift / Enhance) y su motor de transcripción de Premiere.
- La librería musical sin derechos de Adobe y los créditos de Firefly.
- La marca Adobe y el plan Firefly Pro.

## Size

Pantallas 13, flujos 5, entidades 7.
Partes difíciles: (1) mejora de voz con calidad comparable sin artefactos, (2) grabación remota multipista resistente a malas conexiones (WebRTC con grabación local y subida posterior), (3) edición basada en texto que corte audio limpio en los bordes de palabra.
Tamaño: M para tu caso. Enhance, Mic Check y la edición por texto reutilizan la transcripción y el aislador ya mapeados en ElevenLabs; la grabación remota es lo único realmente nuevo y puede esperar.
