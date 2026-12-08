# Recon map: LANDR Plugins (marketplace + plugins propios de LANDR)

Alcance: (a) la tienda/catálogo de plugins y el panel donde el suscriptor los descarga, y (b) las funciones de los plugins hechos por LANDR que aportan algo nuevo a la suite: mastering con IA, cadena vocal (afinación en tiempo real, de-esser, EQ/compresión/saturación, reverb), restauración (ReHance), capas generadas (Layers), composición MIDI (Composer), colaboración desde el DAW (Sessions) y los FX por instrumento.
Fuera a propósito: los ~50 plugins de terceros (Arturia, IK, Spitfire, Tone Empire, etc.). Son productos de otras empresas que LANDR solo revende. VocAlign, RePitch y Revoice ya están mapeados en `synchroarts/`.
Para: uso propio de Alex, dentro de la misma suite
Fecha: 2026-11-21

Nota de método: solo fuentes públicas (página del marketplace y sus fichas). Sin capturas propias; `screens/` vacía.

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | marketplace (es) | https://www.landr.com/es/plugins-es | catálogo completo, filtros por tipo y marca, FAQ de suscripción |
| 2 | Mastering Plugin | https://www.landr.com/es/plugins/mastering-plugin | versiones SE y PRO |
| 3 | ReHance | https://www.landr.com/es/plugins/landr-rehance | restauración con IA: ruido, eco de sala, filtración de instrumentos |
| 4 | Layers | https://www.landr.com/es/plugins/landr-layers | batería, bajo, armonía y texturas que se adaptan a la pista |
| 5 | Composer | https://www.landr.com/es/plugins/landr-composer | acordes, melodías, bajos y arpegios en MIDI |
| 6 | Vocal Plugin Bundle | https://www.landr.com/es/plugins/landr-vocal-plugin-bundle/ | VoxTune, VoxDeEss, VoxChain, VoxVerb |
| 7 | Sessions | https://www.landr.com/es/sessions-es | streaming de audio HQ desde el DAW |
| 8 | Stems | https://www.landr.com/es/plugins/landr-stems | separación con AudioShake |
| 9 | ayuda | https://support.landr.com/hc/es | pendiente |

## Core loop

Suscribirse, entrar al panel, descargar e instalar plugins en el DAW, y usarlos en la sesión (los de IA analizan la pista y proponen un resultado ajustable).

## Screens

Tienda y panel (web):

| ID | screen | route / how to reach | purpose | key components | states seen |
| --- | --- | --- | --- | --- | --- |
| L01 | Marketplace | /es/plugins-es | explorar el catálogo | carrusel de novedades, grilla de tarjetas, filtros por categoría (efectos, producción, instrumentos), tipo (producción vocal, mezcla, masterización...) y marca | filled (conf. alta) |
| L02 | Ficha de plugin | /es/plugins/<slug> | detalle, demo, comprar o suscribirse | capturas, audio demo, precio perpetuo, CTA | conf. media |
| L03 | Panel: mis plugins | app.landr.com, sección Plugins | descargar instaladores y claves | lista de plugins con descarga y licencia | inferido (FAQ) |
| L04 | Precios | /es/precios | planes Essentials, Standard, Pro | tabla mensual/anual | filled |

Ventanas de los plugins propios (dentro del DAW):

| ID | screen | purpose | key components | states seen |
| --- | --- | --- | --- | --- |
| M01 | Mastering Plugin | analizar la mezcla y masterizar con IA | estilo, intensidad, EQ, ancho estéreo, loudness, revisiones A/B | analizando, listo (conf. media) |
| V01 | VoxTune | afinación en tiempo real, sutil o efecto duro | tonalidad/escala, velocidad, humanizar | conf. media |
| V02 | VoxDeEss | quitar sibilancia | umbral, frecuencia, monitor de lo removido | inferido |
| V03 | VoxChain | EQ, compresión y saturación vocal en un panel | macros | inferido |
| V04 | VoxVerb | reverb vocal moderna | tono, amplitud, ambiente | inferido |
| R01 | ReHance | limpiar ruido, eco de sala y filtración de instrumentos | sliders por tipo de problema, A/B | conf. media |
| S01 | Stems | separar stems dentro del DAW | selección de stems, arrastrar al DAW | inferido |
| Y01 | Layers | generar capas que se adaptan a la canción | analizar pista, elegir rol (batería, bajo, armonía, textura), variaciones, arrastrar | inferido |
| C01 | Composer | proponer acordes, melodía, bajo, arpegio en MIDI | tonalidad, estilo, progresión editable, exportar MIDI | inferido |
| X01 | Sessions | tocar y mezclar en remoto desde el DAW | enlace de sesión, chat, streaming HQ | inferido |
| F01 | FX Voice / Beats / Bass / Electric / Acoustic | multiefecto preajustado por instrumento | presets por estilo, pocos macros | conf. media |

## Flows

```
F01 Conseguir y abrir un plugin
    L01 (filtrar) -> L02 -> suscribirse (L04) -> L03 descargar -> instalar -> abrir en el DAW
    edge: plugin de terceros con registro externo, prueba de 3 días sin terceros, cancelar y perder acceso

F02 Masterizar en el DAW
    M01 en el bus master -> analizar -> elegir estilo e intensidad -> A/B con la mezcla -> render

F03 Cadena vocal rápida
    R01 (limpiar) -> V01 (afinar) -> V02 (de-ess) -> V03 (tono) -> V04 (espacio)

F04 Completar un arreglo
    C01 progresión -> Y01 capas de batería y bajo que siguen la canción -> arrastrar al DAW

F05 Sesión remota
    X01 crear sesión -> enviar enlace -> el invitado escucha en HQ y comenta
```

## Components

| component | variants | states | used on |
| --- | --- | --- | --- |
| Tarjeta de plugin | NUEVO, NEW, marca, categoría | hover | L01 |
| Filtros facetados | categoría, tipo, marca | activo, contador | L01 |
| Carrusel de destacados | n/a | autoplay, pausa | L01 |
| Perilla / macro | intensidad, mezcla, tono | default, automatizado | todos los plugins |
| Comparador A/B | original, procesado | n/a | M01, R01 |
| Selector de estilo/preset | por género o por instrumento | n/a | M01, F01 |
| Teclado/rejilla MIDI | progresión de acordes, notas | editable | C01, Y01 |

## Inferred data model

```
Plugin         id, slug, name, vendor, category (efecto|herramienta|instrumento), types[],
               formats (VST, VST3, AU, AAX), license_modes (subscription, perpetual), is_new
               evidence: tarjetas y filtros de L01, FAQ de formatos
               confidence: high
Entitlement    user_id, plugin_id, source (subscription|perpetual|trial), license_key, active_until
               evidence: FAQ "claves y archivos de instalación", pérdida de acceso al cancelar
               confidence: high
MasterRender   id, user_id, input_asset_id, style, intensity, settings (eq, ancho, loudness), revision
               confidence: medium
LayerRequest   id, context_asset_id (la pista), role (drums|bass|harmony|texture), key, bpm, variation_seed
               evidence: "capas que se adaptan al contexto de tu canción"
               confidence: medium
Progression    id, key, style, chords[], melody[], bass[], arp[] (MIDI)
               confidence: medium
Session        id, host_id, guests[], stream_quality
               confidence: guess
```

## Feature matrix

Ver `features.csv`. Must: 7, should: 9, could: 6, skip: 5.

## Out of scope

- Los plugins de terceros y el negocio de reventa: productos y licencias de otras empresas.
- Los instrumentos virtuales basados en librerías de samples grabadas (Guitar, Chromatic, Strata, Horizon, Neon, Retro): el valor está en las grabaciones de LANDR.
- La librería de 3M+ samples, la distribución a plataformas, los cursos y los anticipos de regalías.
- Los modelos de mastering de LANDR y AudioShake (separación): se sustituyen por modelos abiertos o DSP.

## Size

Pantallas 15 (4 web + 11 ventanas de plugin), flujos 5, entidades 6.
Partes difíciles: (1) mastering automático que suene bien en géneros distintos (análisis espectral y de loudness contra referencias), (2) Layers: generar batería y bajo coherentes con una pista ya grabada, (3) afinación en tiempo real con baja latencia si algún día se vuelve plugin.
Tamaño: L para las funciones; la tienda en sí es S y no aporta a uso propio. Lo que más suma a tu suite: mastering, la cadena vocal y ReHance (que, a diferencia de Adobe, limpia filtración de instrumentos, clave para voces grabadas con la banda).
