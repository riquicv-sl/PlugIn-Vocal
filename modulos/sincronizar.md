# Módulo SINCRONIZAR: especificación

Base: los manuales de Revoice Pro 5 (proceso Match) y VocAlign 6 Pro, más VocAlign 7 Pro y Ultra, Waves Sync Vx, y el método clásico de alineamiento temporal dinámico (DTW, Sakoe y Chiba, 1978). Uso propio; nombres y textos propios.

## 1. Qué hace

Toma una **guía** (la voz que manda) y uno o varios **dobles** (dobles, armonías, coros) y ajusta el tiempo de cada doble, y si se pide también su afinación, para que coincidan con la guía sin perder naturalidad. En el flujo de clientes también sirve al revés: poner tu guía exactamente donde el cliente cantó cada palabra, o tu toma exactamente al pulso.

## 2. Controles (paridad con VocAlign y Sync Vx)

| control | qué hace |
| --- | --- |
| Vista multipista | todas las voces en una ventana; cualquier pista puede ser guía; varias guías posibles |
| **Tightness** | 0% = como se cantó, 100% = pegado a la guía |
| **Tolerancia** | diferencias pequeñas (en ms) se dejan como están: es la naturalidad |
| **Regla de flexibilidad** | baja, normal, alta, máxima compresión, máxima expansión; nunca más del doble de estiramiento ni menos de la mitad |
| **Puntos de sincronía** | marcas "esta palabra del doble va con esta de la guía"; se respetan exactamente |
| **Zonas protegidas** | tramos del doble que no se tocan (una sincopa o un adorno a propósito) |
| Detección de inicio y fin | encuentra sola dónde empezar y terminar |
| **Ajuste de tono** | cantidad 0 a 100%; distingue doble de armonía (ver sección 3) |
| Formante y transposición | por pista |
| Presets | por ejemplo "suelto: solo tiempo", "ajustado: tiempo y tono" |
| Vista de energía | muestra dónde no coinciden las sílabas |
| Vista previa | escuchar antes de aplicar |

## 2b. Lo que agregan los manuales de Revoice Pro 5 y VocAlign 6 Pro

**Match transfiere tres cosas, cada una con su interruptor:** tiempo, tono y **nivel** (volumen). Antes solo teníamos tiempo y tono.

| control | qué hace |
| --- | --- |
| Incluir variaciones de tono en la alineación | además de la energía, usa el tono para alinear; sirve en frases ligadas (legato) donde la energía casi no cambia |
| Alineación inteligente con silencios | maneja huecos grandes de silencio en la guía o en el doble |
| Proteger transitorios | menos distorsión en ataques (activado por defecto) |
| **Desplazamiento máximo** | ningún punto se mueve más de X ms de su lugar; con **límite elástico** (activado por defecto) |
| Flexibilidad | más baja, baja, normal (por defecto), alta, máxima compresión, máxima expansión, normal + tono |
| **SmartPitch, decidido por tramo** | Igualar todo a la guía; Igualar solo los unísonos (las armonías quedan intactas); Igualar unísonos y afinar lo demás a la escala de AFINAR |
| **Modo de objetivo** | absoluto; octava más cercana (permite saltos de octava naturales); relativo al inicio de cada frase; monótono |
| **Afinación y Ajuste fino, por separado** | afinación = tendencia de largo plazo; ajuste fino = variaciones cortas como el vibrato. Se puede centrar el doble sin copiarle el vibrato a la guía |
| Desplazamiento de tono y formante | por porcentaje y en forma lineal |
| **Nivel** | fuerza, desplazamiento, conservar el nivel medio del doble, ataque 0.01 s y caída 0.03 s por defecto |
| **Bloqueo** | después de editar a mano, impide que un nuevo proceso automático pise tus ediciones |
| Grupos de proceso | cambiar ajustes de varios dobles a la vez |
| Comparar versiones, deshacer y rehacer | |
| Modo de alta resolución y algoritmo avanzado | menos artefactos en voces agudas o señales puras |
| Automatización en el tiempo | los ajustes de tono pueden variar a lo largo de la canción (por ejemplo, más apretado en el coro) |

## 3. Cómo funciona

1. **Rasgos que no dependen del tono ni del volumen:** la forma del espectro en bandas anchas. Así una armonía a la tercera se alinea igual que un doble al unísono.
2. **DTW con pendiente limitada:** busca la correspondencia óptima cuadro por cuadro, con pasos que nunca estiran más del doble ni comprimen más de la mitad.
3. **Controles sobre el resultado:** tolerancia, suavizado, tightness, zonas protegidas y puntos de sincronía.
4. **Estirado del audio:** con Signalsmith Stretch, conservando formantes, solo donde el mapa cambia.
5. **Ajuste de tono inteligente, por tramo:** cada tramo se clasifica como unísono o armonía según la diferencia local con la guía. Así un doble que canta casi todo al unísono pero hace una armonía en una frase se trata bien en ambas partes. (La primera versión decidía para toda la pista: error corregido gracias al manual de Revoice.)
6. **Nivel:** la envolvente de volumen de la guía se copia al doble, suavizada.

Consejo que da el propio manual antiguo de VocAlign y que se mantiene: ubicar el doble aproximadamente en su lugar antes de alinear, y partir frases muy largas en secciones.

## 3b. Uso clave para clientes: la Ruta A (sin IA)

Revoice está pensado justamente para transferir tiempo, tono, vibrato y nivel de una toma a otra, **incluso de otra persona**. Para un cliente que canta regular, hay dos rutas:

| | **Ruta A: Match** (la voz real del cliente) | **Ruta B: Clonación** (su timbre sobre tu voz) |
| --- | --- | --- |
| Qué se hace | tu toma buena es la guía; la toma del cliente es el doble; se le transfiere tu tiempo, tu afinación y tu dinámica | cantas tú y se convierte a su timbre |
| Calidad | audio real del cliente: lo más natural si su toma es aceptable | depende del modelo; puede sonar artificial |
| Cuándo | el cliente desafina y se atrasa, pero la letra, la pronunciación y el color están bien | el cliente es muy malo, desafina mucho, se quiebra o no puede sostener notas |
| IA y licencias | nada: es procesamiento de señal | modelo de voz, permiso verificado, licencias |

Recomendación: probar siempre primero la Ruta A; si una frase no se salva, reemplazar solo esa frase con la Ruta B. El plugin debe permitir mezclar ambas frase por frase.

## 4. Con ARA y sin ARA

En DAW con ARA, el plugin ve las pistas directamente. Sin ARA (por ejemplo Ableton Live o FL Studio), el flujo es por captura: la guía entra por la cadena lateral (sidechain) o se captura una vez, igual que hace VocAlign en esos programas.

## 5. Pruebas

`sincronizar_dtw.py` pasa 15 pruebas con sílabas sintéticas: un doble que entra tarde, alarga y acorta sílabas y canta una tercera arriba queda alineado con un error medio de 7.5 ms (antes 126.7 ms) y máximo menor a 30 ms; nunca retrocede en el tiempo; tightness 0 no cambia nada; los puntos de sincronía se respetan exactamente; las zonas protegidas conservan su ritmo; un estiramiento imposible da un error claro; SmartPitch por tramo iguala el unísono y deja intacta una armonía dentro de la misma pista; afinación y ajuste fino funcionan por separado; el modo octava no sube de octava; las armonías se afinan a la escala; el nivel copia la envolvente conservando el promedio; el desplazamiento máximo nunca se supera.

## 6. Pendiente de validar con voces reales

Consonantes y sibilancias (alinearlas con más precisión que las vocales), respiraciones, y tomas con mucha reverb. Se mide con el banco de voces reales.
