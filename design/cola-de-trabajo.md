# Cola de trabajo del motor de estudio

Cómo usarla: cuando Alex apruebe una tarea, se le pide a Claude Code: **"Lee design/cola-de-trabajo.md y haz la tarea N."** Una tarea por vez. Cada tarea termina con todas las pruebas en verde (`modulos/correr_pruebas.py` y las del motor) y un aviso a Alex para que la pruebe con audio real.

## Reglas para todas las tareas

1. Seguir el sistema de procesos: cada herramienta es un proceso que se agrega con "+ Proceso", aparece en la pestaña Procesos y tiene su propio inspector.
2. La especificación del módulo manda; su referencia en Python es la verdad numérica: los resultados del motor deben coincidir con ella.
3. Todos los procesos leen la **misma tonalidad y rejilla de escala de la sesión** (la de AFINAR).
4. Nada de recalcular niveles por bloque de audio (bombeo).
5. Cada librería nueva se anota en `model_licenses` o en un archivo `LICENCIAS.md` con su licencia y fuente.

## Librerías

| permitidas (verificar versión al instalar) | prohibidas |
| --- | --- |
| numpy, scipy, soundfile (BSD) | **pedalboard** (GPL v3) |
| Signalsmith Stretch (MIT) para tiempo, tono y formantes; envoltorio `python-stretch` (verificar la licencia del envoltorio) | **Rubber Band** y `pyrubberband` (GPL salvo licencia comercial) |
| librosa (ISC) para análisis | cualquier código AGPL (por ejemplo, VoiceStudio) |
| DeepFilterNet o RNNoise para limpieza (verificar licencia del código y de los pesos) | pesos no comerciales (Vevo y similares) en proyectos de clientes |
| código propio a partir de las referencias de `modulos/` | código copiado de plugins comerciales |

## Tareas

### 1. AFINAR (en curso)
Ver el pedido ya enviado. Terminado cuando: raíz, escala, cinco estados por nota, editor de notas sobre la pista, velocidad, transición, humanizar y flex funcionan con una toma real, y los destinos coinciden con `afinar_escala.py`.

### 1b. AFINAR, segunda parte (ideas de IchiPitchy)
Ver `investigacion/lecciones-ichipitchy.md` y la referencia probada `modulos/afinar_editor.py` (modo simple, curva por puntos con interpolación monótona, vibrato por nota sobre períodos completos, mover y estirar, tonalidad y desvío de La 440). Persistencia de procesos y sesión en la base del motor; editor de notas con doble clic para dar forma a la curva con puntos de control; por nota: formante, mover en el tiempo, estirar y vibrato; modo simple con Nivel y Suavidad sobre los controles detallados; detección de tonalidad y desvío respecto de La 440 al importar; deshacer. Terminado cuando: una frase real se corrige nota por nota a mano y la sesión sobrevive al recargar.

### 1c. GRABAR en el motor
Referencia probada: `modulos/grabar.mjs` (restricciones del micrófono, captura con AudioWorklet, WAV de 24 bits, medición de latencia y alineación) y `modulos/prueba_grabar.mjs`. Grabación desde el micrófono a 24 bits con cancelación de eco, supresión de ruido y control automático de ganancia apagados; contador previo, medidor con aviso de recorte, varias tomas, compensación de latencia por micrófono; aviso de usar audífonos. Sirve para la sesión guiada del cliente (material de entrenamiento con la frase de verificación) y para grabar sobre una pista. Terminado cuando: una toma grabada queda alineada con la pista y pasa la revisión de `clonar_dataset.py`.

### 2. LIMPIAR (modo rápido)
Seguir `modulos/limpiar.md` y `modulos/limpiar_mezcla.py`. Proceso "Limpiar" sobre una pista o frase: perilla principal de -100 a +100, seis bandas que solo reducen, maestro de proceso, reflejos, compuerta de ambiente, ganancia por banda, solo y delta por banda; A/B contra el original. En el modo profundo, separar también la voz principal de los coros de fondo. Modelo de máscara: DeepFilterNet o RNNoise, con su licencia verificada; probar primero con una toma **cantada** y avisar si daña notas largas o vibrato. Terminado cuando: la mezcla coincide con la referencia y una toma cantada real suena mejor sin artefactos en notas largas.

### 3. COROS
Seguir `modulos/coros.md` y `modulos/coros_armonia.py`. Proceso "Coros" sobre la guía o el resultado: hasta 8 voces con modo diatónico, cromático o nota fija, fino, formante, retardo, filtro, paneo, nivel y humanizar; usar la escala de la sesión; generador de notas con tolerancia; mapas de acordes (Spread y Fold); vista de carriles por voz como en la maqueta. Cambio de tono con Signalsmith Stretch y corrección de formantes. Incluir **dobles al unísono** como tipo de voz (cada doble con su propio pequeño desfase de tiempo y afinación) y un **modo rápido** con un interruptor: tercera, quinta y octava diatónicas que heredan el vibrato y el movimiento de la voz original. Timbre IA por voz queda para la tarea 6. Terminado cuando: las terceras y quintas diatónicas coinciden con la referencia y suenan naturales sobre una toma real.

### 4. MEZCLA (cadena vocal y consola)
Seguir `modulos/mezcla.md`, `modulos/mezcla-consola.md`, `modulos/mezcla_dinamica.py` y `modulos/consola_nolineal.py`. Proceso "Mezcla" sobre el resultado: cadena reordenable con EQ de 8 nodos, compresor (con dos en paralelo), de-esser independiente del nivel, compuerta con piso y expansión **limitada a +12 dB**, saturación, reverb de placa propia (diseño de Dattorro, sin copiar código GPL), delay y limitador; carácter de consola (Británico clásico, Británico VCA, Americano discreto, Limpio) con drive de compensación fija. Todo con código propio o librerías permitidas: **no usar pedalboard**. Terminado cuando: coincide con las referencias y el historial A/B/C/D funciona.

### 5. SINCRONIZAR completo
Completar la Ruta A con lo que falta de `modulos/sincronizar.md`: puntos de sincronía y zonas protegidas editables en la línea de tiempo, desplazamiento máximo con límite elástico, modos SmartPitch y de objetivo en el inspector, nivel con ataque y caída, bloqueo de ediciones manuales. Terminado cuando: las 15 pruebas de `sincronizar_dtw.py` coinciden con el motor y se puede marcar un punto de sincronía arrastrando.

### 6. CLONAR y ESTILO
Revisar la Ruta B contra `modulos/clonar.md` y `modulos/estilo.md`: perfil de estilo del cliente (vibrato, ataques, tendencia rítmica) con dosis por rasgo; timbre IA por voz en COROS; marca de agua inaudible en toda salida con voz clonada (registrar en `output_watermarks`; verificar la licencia de la herramienta de marca de agua). Terminado cuando: la Ruta B aplica el estilo sin copiar el desafine y toda salida B lleva marca de agua.

### 6b. VOZ DESDE LETRA Y MELODÍA (investigación)
Ver `investigacion/lecciones-audimee.md`. Prototipo: melodía MIDI (dibujada o importada) más letra en español, cantada por un sintetizador de canto abierto y luego convertida al timbre elegido con RVC. Antes de empezar, verificar licencias del sintetizador y de cada banco de voz (muchos son no comerciales) y avisar a Alex. Volver a cantar una palabra suelta; hasta seis voces apiladas; exportar WAV y MIDI. Terminado cuando: una frase en español con letra escrita suena inteligible y con el timbre elegido.

### 7. PULIDO
`/impeccable polish`, presets por género de Alex (salsa, cumbia, bachata, pasillo, sanjuanito, balada, reguetón) cuando él entregue sus cadenas, y guardado y apertura de sesiones de cliente completas.
