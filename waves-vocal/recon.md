# Recon map: Waves (línea vocal)

Alcance: el plugin enviado (Clarity Vx) y el resto de la línea vocal de Waves que aparece en la misma página: Clarity Vx Pro y DeReverb, Sync Vx, Waves Tune y Tune Real-Time, Harmony, OVox, Vocal Rider, Vocal Bender, DeBreath, Sibilance, Silk Vocal y Key Detector.
Fuera: los más de 240 plugins restantes (consolas, guitarras, instrumentos, mastering, sonido en vivo).
Para: el plugin vocal de Alex (uso propio)
Fecha: 2026-11-21

Nota de método: página oficial de Clarity Vx, que incluye las descripciones oficiales de todo el catálogo. Sin capturas propias.

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | Clarity Vx | https://www.waves.com/plugins/clarity-vx | limpieza neural; incluye catálogo completo con descripciones |
| 2 | Sync Vx | https://www.waves.com/plugins/sync-vx | alinear tiempo y afinación de capas a la principal |
| 3 | Waves Harmony | https://www.waves.com/plugins/waves-harmony | hasta 8 voces desde una |
| 4 | Waves Tune Real-Time | https://www.waves.com/plugins/waves-tune-real-time | afinación en vivo para cantantes |
| 5 | Key Detector | https://www.waves.com/plugins/key-detector | detecta tonalidad y la envía a Tune y Harmony |
| 6 | OVox | https://www.waves.com/plugins/ovox-vocal-resynthesis | resíntesis: vocoder, talkbox, morphing |

## Core loop

Cada plugin hace una sola tarea muy bien; el productor arma la cadena. Lo nuevo que aporta: herramientas compartiendo datos (la tonalidad detectada viaja a la afinación y a las armonías).

## Plugins y lo que aportan

| plugin | qué hace | módulo del plugin vocal |
| --- | --- | --- |
| Clarity Vx / Pro | limpieza de ruido por red neuronal, en tiempo real y automatizable | LIMPIAR |
| Clarity Vx DeReverb / Pro | quitar reverb de sala en tiempo real | LIMPIAR |
| DeBreath | controlar cuánta respiración se oye y rellenar con tono de sala | LIMPIAR |
| Sibilance | de-esser por resíntesis, transparente | LIMPIAR / MEZCLA |
| Sync Vx | alinear tiempo y afinación de capas a la principal | SINCRONIZAR |
| Waves Tune | editor de afinación con piano roll | AFINAR |
| Waves Tune Real-Time | afinación en vivo para estudio y escenario | AFINAR en vivo |
| Vocal Bender | pitch y formante en tiempo real, cero latencia | AFINAR en vivo / EN VIVO |
| Harmony | hasta 8 voces de armonía, cada una con pitch, formante, paneo, retardo, filtro | COROS |
| Key Detector | tonalidad con IA, enviada a Tune y Harmony | compartido por todos |
| Vocal Rider | nivelación automática | MEZCLA |
| Silk Vocal | supresión de resonancias con 2000 bandas | MEZCLA |
| OVox | sintetizador controlado por la voz: vocoder, talkbox, morphing | creativo (futuro) |

## Inferred data model

```
SharedKey      session_id, key, scale, confidence, source (detected|manual)
               evidence: Key Detector envía la tonalidad a Tune y Harmony
               confidence: high
HarmonyVoice   id, interval o nota, formant, pan, delay_ms, filter, mod
               evidence: descripción de Harmony
               confidence: high
```

## Feature matrix

Ver `features.csv`. Must: 6, should: 7, could: 3, skip: 3.

## Out of scope

- El catálogo no vocal, las emulaciones de hardware con licencias de marcas (SSL, API, Abbey Road) y los presets de ingenieros famosos (StudioVerse).
- Waves Neural Networks y la marca.

## Size

Aporta dos ideas de arquitectura más que pantallas: (1) una tonalidad compartida que todos los módulos leen, y (2) separar limpieza neural en tiempo real (Clarity) de la limpieza offline más profunda.
Tamaño para el plugin: M (DeBreath, Vocal Rider, Silk y Key Detector son DSP y análisis; el resto ya está en otros módulos).
