# Módulo LIMPIAR: especificación

Dos modos. El **rápido** sigue el manual de Waves Clarity Vx Pro (limpieza neural en tiempo real, dentro del plugin, sin internet). El **profundo** suma lo mapeado de LANDR ReHance, Adobe Enhance y Waves DeBreath (offline, en el motor de IA). Uso propio; nombres y textos propios.

## 1. La idea central (de Clarity)

La red neuronal no "procesa el audio": solo estima, en cada frecuencia y momento, cuánto es voz y cuánto es ambiente (una máscara). Todo lo demás es una mezcla controlada entre la entrada y esa separación. Por eso el resultado es ajustable y transparente.

Flujo de señal:

```
entrada -> análisis (cadena lateral: modo y sensibilidad, no cambia el audio)
        -> red: máscara voz / ambiente
        -> reflejos (suaviza la caída para conservar colas naturales)
        -> proceso por banda (6 bandas, maestro que las mueve juntas)
        -> perilla principal (voz <-> ambiente)
        -> compuerta de ambiente (tramos sin voz)
        -> ganancia pura por banda
        -> salida (nivel, ancho estéreo, limitador)
```

## 2. Controles del modo rápido

| control | rango | qué hace |
| --- | --- | --- |
| **Perilla principal** | -100 a +100 | +100 solo voz, 0 sin proceso, -100 solo ambiente (sirve para quitar la voz y quedarse con el fondo) |
| **Red** | Amplia, Amplia agudos, Enfocada, Ligera | Amplia conserva voces secundarias; Enfocada aísla solo la voz principal (útil contra la filtración de otros cantantes o del público); Ligera gasta poco CPU, pensada para voz hablada |
| **Proceso por banda** | 6 bandas, cortes ajustables (80, 300, 1k, 3.5k, 8k Hz) | cada barra solo reduce el proceso en su banda, nunca lo aumenta |
| **Maestro de proceso** | 0 a 100 | mueve las 6 barras juntas conservando proporciones; vuelve al punto de partida |
| **Solo, bypass y delta por banda** | | delta = escuchar solo lo que se quita |
| **Ganancia pura por banda** | ±dB | después de la red, sin derrame entre bandas |
| **Reflejos** | 0 a 1000 ms (típico 30 a 200) | más alto conserva la sala natural, demasiado alto suena a placa |
| **Análisis** (estéreo) | Simple o Doble | doble analiza cada canal por separado: más preciso, más CPU |
| **Sensibilidad** | Normal o Alta | alta mejora la detección con mucho ruido, sobre todo siseo |
| **Compuerta de ambiente** | mezcla 0 a 100, umbral abrir -32 dB y cerrar -37 dB, ataque y relajación 15 ms | baja aún más el fondo entre frases; solo actúa si queda ambiente |
| **Reiniciar y reinicio automático** | auto: tras 200 ms de silencio | la red se reinicia al parar para que cada reproducción sea igual |
| **Salida** | nivel, ancho, limitador | |

Detalle del manual que conviene copiar: al reproducir en bucle la red se adapta y mejora en cada pasada; para tramos difíciles se puede grabar el bucle varias veces.

## 3. Modo profundo (offline, motor de IA)

- Eco y reverb de sala (dereverb), ruido, y **filtración de instrumentos** (la voz grabada junto a la banda), como ReHance.
- **Respiraciones:** cuánto se oye cada respiración, rellenando con tono de sala donde se baja, como DeBreath.
- **Proteger no verbales:** risas, gritos y reacciones se conservan (falla conocida de Adobe Enhance v2).
- **Sibilancia:** de-esser transparente.
- Separación de stems si la voz viene dentro de una mezcla.

## 4. El punto delicado: cantar no es hablar

El propio manual advierte que su red Ligera no está pensada para voces cantadas. La mayoría de los modelos abiertos de limpieza se entrenaron con voz hablada y pueden dañar notas largas, vibrato y armónicos. Plan:

1. Probar los candidatos abiertos (DeepFilterNet y RNNoise para el modo rápido; separadores tipo Demucs o RoFormer y un dereverb abierto para el profundo) con un banco de tomas cantadas propias.
2. Si suenan mal en canto, ajustar (fine-tune) el modelo con grabaciones de voz cantada limpia mezcladas con ruido y salas, que se pueden generar en el estudio.
3. La red Ligera queda marcada "para voz hablada" en la interfaz.

## 5. Cambio en la arquitectura

Clarity demuestra que una red pequeña puede correr en tiempo real dentro del plugin, en CPU y sin nube. Se ajusta la regla: **redes pequeñas y rápidas (modo rápido de LIMPIAR) corren dentro del plugin con ONNX Runtime en CPU**; las grandes (modo profundo, clonación, coros IA) siguen en el motor aparte.

## 6. Modelo de datos

```
CleanFast   network (amplia|amplia_agudos|enfocada|ligera), main (-100..100), crossovers[5],
            band_process[6], process_master, band_gain_db[6], band_solo[6], band_bypass[6], band_delta[6],
            reflections_ms, analysis (simple|doble), sensitivity (normal|alta),
            gate (mix, open_db, close_db, attack_ms, release_ms), auto_reset, output (level, width, limiter)
CleanDeep   noise, room, bleed, breath_db, protect_nonverbal, sibilance, stems
```

## 7. Pruebas

`limpiar_mezcla.py` pasa 10 pruebas: perilla en 0 no cambia nada, +100 deja solo voz, -100 solo ambiente; las barras de banda solo reducen; el maestro conserva proporciones y converge en los extremos; la ganancia pura no toca otras bandas; la compuerta actúa solo entre frases y solo si queda ambiente; los reflejos suavizan la caída.
