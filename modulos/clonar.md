# Módulo CLONAR: especificación y manual reunido

No hay un manual único para clonar voces cantadas: el conocimiento está repartido en la documentación de los proyectos abiertos y en las guías de las empresas. Este documento lo reúne. Fuentes principales: la documentación y el FAQ de RVC (Retrieval-based Voice Conversion, proyecto abierto), el README y la evaluación de Seed-VC (proyecto abierto), las guías de clonación de ElevenLabs y la página de CloneVoice. Uso propio; solo voces con permiso.

## 1. Dos motores, dos usos

| | **Clon rápido** (sin entrenar) | **Clon entrenado** |
| --- | --- | --- |
| Motor de referencia | Seed-VC (cero entrenamiento, modelo para canto a 44.1 kHz) | RVC v2 (entrenado por voz) |
| Audio necesario | de 1 a 30 s de referencia | de 10 a 50 min; con timbre muy característico y calidad alta, de 5 a 10 min |
| Tiempo | inmediato | minutos a horas según GPU y épocas |
| Calidad | más parecido a la voz, algo menos limpio | más limpio y estable |
| Para qué | probar ideas, coros con muchas voces, voz por prompt | tu voz principal y las voces de la banda |

La evaluación publicada de Seed-VC lo confirma: frente a modelos RVC entrenados se parece más a la voz objetivo, pero su calidad de audio medida es algo menor. Por eso conviene tener los dos.

Riesgo a vigilar: el repositorio original de Seed-VC quedó archivado (solo lectura) en noviembre de 2025. Se puede usar, pero no va a recibir arreglos; elegir una copia mantenida o tener alternativa.

## 2. Cómo grabar el material (protocolo para canto)

Las guías coinciden en una regla: **el modelo copia todo lo que hay en el audio**, también el ruido y la sala. Entrada buena y constante = clon bueno y constante.

1. **Voz sola y seca:** sin música, sin otras voces, sin reverb ni efectos; sala lo más "muerta" posible (un edredón grueso ayuda).
2. **Equipo constante:** mismo micrófono, misma distancia (unos dos puños), filtro antipop, mismo nivel de ganancia en todas las sesiones.
3. **Formato:** WAV de 24 bits a 44.1 o 48 kHz, mono. Nada comprimido en la cadena de grabación.
4. **Cobertura musical (propio para canto):** todo el registro del cantante (graves, medios, agudos, falsete), vocales abiertas y cerradas, dinámicas suave y fuerte, notas largas con y sin vibrato, frases rápidas, y los estilos que se van a usar (por ejemplo, salsa y balada se cantan distinto).
5. **Sin errores ni silencios largos:** cortar repeticiones, toses y silencios de más de unos segundos.
6. **Calidad antes que cantidad:** mejor 20 minutos excelentes que 60 desparejos.

## 3. Entrenar (parámetros de RVC, explicados)

- **Detección de tono:** RMVPE, el método recomendado por RVC: mejores resultados, más rápido y con menos recursos que CREPE completo, y evita el problema del sonido apagado.
- **Épocas:** con material ruidoso, de 20 a 30 bastan (más no mejora); con material limpio, abundante y de timbre uniforme, se puede subir hasta unas 200.
- **Frecuencia del modelo:** 40 o 48 kHz para música.
- **Seguir entrenando con más material:** posible sin empezar de cero.
- **Resultado:** el modelo (unos 60 MB) más su archivo índice.

## 4. Usar el clon (parámetros de conversión)

| parámetro | qué hace | punto de partida |
| --- | --- | --- |
| Transposición | semitonos; +12 o -12 al cambiar entre voz masculina y femenina | 0 |
| Tasa de índice | cuánto se acerca al timbre del entrenamiento y evita que "se cuele" el timbre de la voz de origen; si el material de entrenamiento es peor que la toma, bajarla | 0.5 a 0.8 |
| Protección de consonantes | conserva consonantes y respiraciones sin convertir, para que no suenen raras | 0.33 |
| Mezcla de envolvente (RMS) | cuánto respeta la dinámica de la toma original | 0.5 |
| Filtro de tono | suaviza saltos falsos del detector | 3 |

Orden obligado en el plugin: **LIMPIAR antes de CLONAR** (la reverb y el ruido de la toma pasan al resultado).

## 5. Latencia en vivo: corrección importante al plan

Las cifras reales de los proyectos abiertos son: RVC logra unos 170 ms de punta a punta; Seed-VC, unos 300 ms de algoritmo más unos 100 ms del equipo. Eso sirve para escuchar el resultado o para efectos, pero **es demasiado para que un cantante se monitoree mientras canta**. El módulo EN VIVO queda así:
- Uso realista: ensayo, preescucha, streaming, efectos; para escenario, monitorear la voz original y enviar la convertida a la sala.
- La cifra de menos de 50 ms que anuncia Voice.ai es para voz hablada y con buena GPU; hay que medir antes de prometer.
- Objetivo de investigación: modelos más pequeños para bajar la latencia.

## 6. Permiso y verificación (no negociable)

- Solo la propia voz o voces con permiso escrito, registrado en la base (ya exigido por el esquema).
- **Verificación del dueño**, como hace ElevenLabs con su clon profesional: antes de entrenar, la persona graba una frase al azar que el sistema le muestra, y el plugin comprueba que es la misma voz del material.
- CloneVoice y ElevenLabs piden confirmar que la voz es propia o autorizada; el plugin hace lo mismo y lo guarda.
- Revocar un permiso desactiva la voz y sus coros (regla en la base, probada).
- **Retención:** el permiso dice qué pasa con el modelo al terminar (borrar, entregar al cliente o conservar); por defecto, borrar.
- **Cifrado:** material y modelos de clientes se guardan cifrados; si se entrena en una GPU alquilada, se borran del servidor al terminar.

## 7. Pruebas

`clonar_dataset.py` pasa 6 pruebas: corta en los silencios, descarta trozos de menos de 1 s y parte los de más de 10 s; aprueba una toma limpia; detecta ruido de fondo alto y recorte; avisa cuando faltan minutos de material.
