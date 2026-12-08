# Recon map: iZotope Nectar 4 (plugin de mezcla vocal)

Alcance: Nectar 4 (Elements, Standard, Advanced). Se mencionan RX 12 y VocalSynth 2 solo donde suman al plugin vocal.
Para: el plugin vocal de Alex (uso propio)
Fecha: 2026-11-21

Nota de método: página oficial de la colección Nectar (fuente 1). Sin capturas propias; módulos internos inferidos de la descripción oficial y de la lista de ediciones.

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | colección Nectar | https://www.izotope.com/collections/nectar | ediciones y precios, Vocal Assistant, matching, Auto-Level, Voices, Backer, unmasking |
| 2 | blog Vocal Assistant | https://www.izotope.com/community/blog/nectar-vocal-assistant | qué ajusta el asistente: EQ, sibilancia, espacio |
| 3 | comparar ediciones | https://www.izotope.com/products/nectar-advanced?tab=compare | pendiente: módulos por edición |
| 4 | RX 12 | https://www.izotope.com/collections/rx | referencia de restauración (pendiente) |
| 5 | VocalSynth 2 | https://www.izotope.com/products/vocalsynth | efectos creativos de voz (pendiente) |

## Core loop

Insertar Nectar en la voz, dejar que el Vocal Assistant escuche y proponga una cadena completa, y retocar módulo por módulo.

## Screens (ventanas del plugin)

| ID | screen | purpose | key components | states |
| --- | --- | --- | --- | --- |
| N01 | Vocal Assistant | analizar la voz y proponer cadena | botón de escuchar, estilo, intensidad, resultado editable | escuchando, propuesta lista |
| N02 | Cadena de módulos | ver y ordenar los procesos | slots de módulo (EQ, compresión, de-esser, saturación, reverb, delay, pitch, gate, dimension) | activo, bypass |
| N03 | Matching | copiar tono y volumen de una acapella de referencia | carga de referencia, curva aprendida, cantidad | sin referencia, aplicado |
| N04 | Auto-Level (ALM) | nivelar la voz automáticamente | objetivo, rango, velocidad | conf. media |
| N05 | Voices | capas de voz (dobles y armonías) | cantidad de voces, desafinación, ancho | inferido |
| N06 | Backer | coristas artificiales que siguen la voz | voces, estilo, nivel | inferido |
| N07 | Unmasking | abrir espacio a la voz frente a la pista | elegir pista de referencia (sidechain), cantidad | inferido |

## Inferred data model

```
ChainPreset    id, name, modules[] (tipo, orden, params), source (assistant|user)
Reference      id, asset_id, tonal_curve[], loudness_lufs
AssistantRun   id, input_asset_id, style, intensity, result_chain_id
```

## Feature matrix

Ver `features.csv`. Must: 5, should: 5, could: 3, skip: 3.

## Out of scope

- Los modelos de iZotope y la marca; los presets de ingenieros famosos.
- La suscripción iZotope Pro y el resto del catálogo (Ozone, Neutron).

## Size

Partes difíciles: (1) un asistente que proponga una cadena que suene bien en voces muy distintas, (2) matching de tono por referencia sin sonar a copia, (3) unmasking estable en tiempo real.
Tamaño para el plugin: M. Es casi todo DSP clásico más un analizador; aporta el módulo MEZCLA.
