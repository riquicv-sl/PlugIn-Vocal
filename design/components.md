# Componentes del plugin vocal

Base: JUCE (LookAndFeel propio que lee los tokens de `tokens.json`, generados a `Tokens.h`). Iconos: Lucide (ISC/MIT), dibujados como paths. Fuentes abiertas: Inter y JetBrains Mono, incrustadas en el binario.

## Estructura de la ventana

```
+------------------------------------------------------------------+
| Header: nombre | tonalidad de sesión | motor (GPU, latencia) | A/B |
+------------------------------------------------------------------+
| Cadena: [LIMPIAR] > [AFINAR] > [SINCRONIZAR] > [COROS] > [MEZCLA]  |
|         + pestañas aparte: CLONAR · EN VIVO · VOZ POR PROMPT       |
+-----------------------------------------------+------------------+
| Editor central (cambia por módulo):           | Inspector        |
|  AFINAR: notas sobre curva de pitch           | perillas y       |
|  SINCRONIZAR: guía + dubs superpuestos        | controles del    |
|  COROS: carriles por voz                      | módulo activo    |
|  MEZCLA: channel strip                        |                  |
+-----------------------------------------------+------------------+
| Footer: Asistente | Capturar/arrastrar clip | Render | medidores   |
+------------------------------------------------------------------+
```

Decisión clave contra el "laberinto": los cinco módulos de proceso forman una **cadena** visible en orden (como Nectar). Se ve todo el recorrido de la voz, cada paso se activa o se salta, y el botón **Asistente** propone la cadena entera. CLONAR, EN VIVO y VOZ POR PROMPT son herramientas de voz, no pasos de la cadena, y viven aparte.

## Componentes

```
Chain step (paso de la cadena)
  variants  proceso (LIMPIAR...MEZCLA), herramienta (CLONAR, EN VIVO, PROMPT)
  states    activo (seleccionado), encendido, bypass (atenuado), procesando (barra fina), error, necesita render
  tokens    surface-2, borde accent si seleccionado, texto xs/600 mayúsculas
  a11y      botón real; flechas izq/der recorren; espacio = bypass
```

```
Knob (perilla)
  sizes     sm 32px, md 48px, lg 64px
  states    default, hover, arrastrando, foco (anillo accent 2px), deshabilitado, automatizado (punto accent)
  input     arrastre vertical; shift = fino; doble clic = valor por defecto; rueda; escribir valor
  tokens    surface-2, arco accent, valor en mono sm
  a11y      parámetro del host (automatizable), flechas cambian valor, lector lee nombre y valor con unidad
```

```
Note blob (nota de AFINAR)
  states    default (note), seleccionada (note-selected), en escala, fuera de escala (borde warning), editada
  input     arrastrar = mover tono; bordes = duración; doble clic = centrar; alt = partir
  over      curva fina de pitch encima, rejilla de escala de la sesión
```

```
Waveform lane (carril de onda)
  variants  guía (wave-guide), dub (wave-dub), resultado
  states    vacío (soltar un clip aquí), analizando, listo, procesado, zona protegida (sombreado), sync point (marcador)
```

```
Voice lane (carril de voz de COROS)
  fields    intervalo o nota, timbre (voz clonada o sin cambio), formante, paneo, retardo, nivel
  states    activo, mute, solo, procesando con IA
```

```
Character selector (MEZCLA)
  options   Británico clásico · Británico VCA · Americano discreto · Limpio
  states    seleccionado, hover
  extras    drive de entrada, variación por instancia
```

```
Engine pill (estado del motor)
  states    conectado (success), ocupado con % (accent), sin GPU (warning), desconectado (danger, con "Reintentar")
  a11y      texto además del color
```

```
Key pill (tonalidad de la sesión)
  states    detectada (con confianza %), manual, sin detectar
  input     clic abre selector de tonalidad y escala
```

```
Meter (medidor)
  segments  meter-ok hasta -6 dBFS, meter-hot hasta -1, meter-clip
  extras    pico retenido, LUFS corto en MEZCLA
```

```
Consent badge (CLONAR)
  states    con permiso (success), sin permiso (bloquea uso, danger)
```

```
Toast de trabajo
  states    en cola, procesando %, listo (con "Escuchar"), error (con causa y "Reintentar")
```

## Estados vacíos (texto propio)

- AFINAR sin audio: "Arrastra un clip de voz aquí o pulsa Capturar y reproduce la pista."
- SINCRONIZAR sin guía: "Elige la toma guía y luego las que quieres ajustar a ella."
- CLONAR sin voces: "Todavía no hay voces. Empieza por la tuya: necesitas unos minutos de voz seca y tu permiso registrado."
- Motor desconectado: "El motor de IA no está corriendo. Las funciones en tiempo real siguen activas."
