# Recon map: Voice.ai (cambiador de voz en tiempo real)

Alcance: lo que aporta al plugin vocal: el cambio de voz por IA en vivo (Live Mode), la clonación desde ~10 s, el micrófono virtual y la limpieza integrada en el mismo flujo en vivo. También sus herramientas online de audio, porque coinciden con módulos ya mapeados.
Fuera a propósito: agentes de voz telefónicos y TTS empresarial (otro producto).
Para: el plugin vocal de Alex (uso propio)
Fecha: 2026-11-21

Nota de método: fuentes públicas (sitio oficial, reseñas y guías de 2026). Sin capturas propias.

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | sitio oficial | https://voice.ai/ | productos, clonación desde 10 s, herramientas online |
| 2 | página del voice changer | https://voice.ai/voice-changer | Live Mode, Voice Universe, soundboards |
| 3 | reseña 2026 | https://www.aixploria.com/?p=12070 | micrófono virtual; tiempo real solo en Windows; quejas de cobros |
| 4 | explicación técnica | https://voxbooster.com/blog/voice-ai-voice-changer | tubería: captura por buffers, conversión, salida a micrófono virtual |
| 5 | ficha técnica | https://devtoollab.com/ai-tools/voice-ai | latencia declarada bajo 50 ms, limpieza dentro del flujo en vivo |
| 6 | guía de uso | https://androidauthority.com/what-is-voice-ai-features-3410827 | pestaña Live Mode, botón Start Live, cable virtual |

## Core loop

Elegir una voz (propia o de la librería), pulsar "Start Live", y tu micrófono sale convertido en tiempo real hacia cualquier programa que lo use. También sirve sobre archivos grabados.

## Screens (app de escritorio)

| ID | screen | purpose | key components | states seen |
| --- | --- | --- | --- | --- |
| A01 | Selector de voces | elegir la voz destino | grilla de voces, búsqueda, favoritos, preview | filled |
| A02 | Live Mode | convertir el micrófono en vivo | botón Start/Stop Live, entrada de micrófono, monitoreo, ajuste de latencia y calidad | detenido, en vivo (conf. alta) |
| A03 | Archivo | convertir audio grabado | uploader, voz, render | inferido |
| A04 | Clonación | crear voz propia | grabar o subir muestra corta, entrenamiento (~3 min) | entrenando, lista |
| A05 | Voice Universe | librería comunitaria de miles de voces | grilla, categorías, descargar | filled |
| A06 | Soundboard | disparar clips con atajos | botones, atajos de teclado | inferido |
| A07 | Ajustes de audio | dispositivos y rendimiento | micrófono físico, cable virtual, buffer, supresión de ruido | inferido |

## Flows

```
F01 Cambiar mi voz en vivo
    A07 (elegir micrófono) -> A01 (voz) -> A02 Start Live -> en el otro programa elegir el micrófono virtual
    edge: GPU débil (latencia alta o cortes), buffer muy chico (crujidos), Mac (sin modo en vivo completo)

F02 Clonar mi voz para usarla en vivo
    A04 (grabar muestra) -> entrenar -> aparece en A01 -> A02

F03 Convertir un archivo
    A03 (subir) -> voz -> render -> descargar
```

## Cómo funciona por dentro (lo que importa copiar)

1. Captura del micrófono en buffers pequeños: más chicos = menos latencia pero más carga.
2. Limpieza de ruido en el mismo flujo.
3. Conversión de voz por IA bloque a bloque (modelos tipo RVC en modo streaming).
4. Salida a un dispositivo de audio virtual que los demás programas ven como un micrófono normal.

## Feature matrix

Ver `features.csv`. Must: 5, should: 5, could: 4, skip: 5.

## Huecos que deja (para superarlo)

- El modo en vivo es solo para Windows; el plugin puede ofrecerlo también en Mac con Apple Silicon.
- Está pensado para hablar en juegos y llamadas, no para cantar: no cuida afinación, vibrato ni la calidad de estudio.
- No vive dentro del DAW: no hay compensación de latencia ni automatización.

## Out of scope

- Voice Universe y las voces de famosos o personajes: voces de terceros sin consentimiento.
- Agentes de voz telefónicos, TTS empresarial, soundboards de juegos.
- Su marca y sus modelos.

## Size

Pantallas 7, flujos 3.
Parte difícil: conversión de voz cantada en tiempo real con latencia baja y estable, en Mac y Windows, sin crujidos.
Tamaño para el plugin: L. Es un módulo nuevo (EN VIVO) que reutiliza los modelos de voz de CLONAR.
