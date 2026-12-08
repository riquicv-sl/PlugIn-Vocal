# Auditoría del proyecto (2026-11-21)

Revisión completa de documentos, código de referencia, base de datos y maqueta. Todo lo corregido pasa `modulos/correr_pruebas.py` (11 archivos, 109 pruebas).

## Errores encontrados y corregidos

| # | dónde | error | corrección |
| --- | --- | --- | --- |
| 1 | `afinar_escala.py` | con notas "quitada ↑/↓" sin nota legal en esa dirección, el afinador fallaba (error del programa) | se comporta como quitada normal; prueba nueva |
| 2 | `coros_armonia.py` | las armonías solo funcionaban con 12 notas por octava; con cuartos de tono (maqam) daban notas equivocadas | trabaja con cualquier rejilla; prueba con maqam Rast |
| 3 | `consola_nolineal.py` | la compensación de ganancia se recalculaba en cada bloque de audio: en tiempo real el volumen habría "bombeado" | compensación fija calibrada; prueba de que por bloques suena idéntico |
| 4 | `consola_nolineal.py` | las variantes de canal cambiaban entre sesiones (un proyecto no sonaba igual al reabrirlo) | semilla estable; ya corregido antes y verificado |
| 5 | `limpiar_mezcla.py` | el control de reflejos existía pero no se aplicaba, y su descripción hablaba de la máscara equivocada | integrado sobre la máscara de voz; prueba nueva |
| 6 | `estilo_cliente.py` | notas cortas daban medidas de vibrato falsas; la tendencia rítmica estaba prometida en el documento pero no existía | notas cortas se ignoran; tendencia rítmica implementada sin copiar notas fuera de tiempo |
| 7 | `clonar_dataset.py` | un audio de menos de 2 s hacía fallar la revisión | aviso claro en lugar de error |
| 8 | `schema.sql` | no había dónde guardar la verificación del dueño, el estilo, los proyectos de clientes ni las licencias; una voz podía crearse con permiso sin verificar; revocar un permiso no desactivaba sus voces | 3 tablas nuevas y 3 reglas automáticas, probadas (`prueba_schema.py`) |
| 9 | `schema.sql` | nada impedía usar un modelo no comercial (Vevo) en un trabajo pagado | regla que lo bloquea en proyectos de clientes |
| 10 | `architecture.md` | EN VIVO decía "mientras cantas" con latencia "baja"; las cifras reales (170 a 400 ms) no permiten monitorearse | corregido el uso y la cifra |
| 11 | `architecture.md` | el orden de construcción contradecía la ruta corta (motor de estudio primero) | unificado con `plan-rapido.md` |
| 12 | `architecture.md` | detector de tono distinto en documentos (CREPE vs RMVPE) | cada uso con su detector, explicado |
| 13 | `architecture.md` | no consideraba que Ableton Live no soporta ARA (hasta donde sé) | en Ableton el flujo es por captura |
| 14 | `architecture.md` | sin cifrado ni borrado de material de clientes (dato personal sensible) | cifrado y retención definidos |
| 15 | `architecture.md` | "para uso propio casi todo vale": falso si hay clientes que pagan | aclarado: trabajar con clientes es uso comercial |
| 17 | `sincronizar_dtw.py` | el ajuste de tono decidía "unísono o armonía" para toda la pista: un doble casi todo al unísono con una frase de armonía se habría arruinado (detectado al leer el manual de Revoice Pro 5) | decisión por tramo, con los tres modos de SmartPitch; 6 pruebas nuevas |
| 16 | maqueta | la tonalidad de arriba no cambiaba al elegir otra escala; latencia irreal de 38 ms | enlazada a la escala elegida; latencia realista |

## Lo que todavía no está resuelto (y no se puede resolver solo escribiendo)

1. ~~SINCRONIZAR sin especificación~~: **resuelto** (`modulos/sincronizar.md` y `sincronizar_dtw.py`, 9 pruebas).
2. **Todas las pruebas usan señales sintéticas.** Falta el banco de voces reales (tuyas, de la banda y de clientes con permiso) para medir calidad de verdad.
3. **Limpieza con voz cantada:** los modelos abiertos se entrenaron con voz hablada; hay que probarlos con canto antes de confiar.
4. **Licencias por verificar:** Seed-VC, TCSinger, GTSinger, chowdsp_wdf, cada checkpoint de limpieza y separación.
5. **Revisión legal:** el contrato de uso de voz con clientes y el tratamiento de datos personales deben pasar por un abogado.
6. **VOZ POR PROMPT** sigue siendo investigación.
