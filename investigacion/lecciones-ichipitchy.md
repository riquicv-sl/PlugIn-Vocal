# Lecciones de IchiPitchy para el motor de estudio

Fuente: ichipitchy.com (estudio vocal en el navegador: afinación, armonías, mezcla). Se toman ideas de funcionamiento, no código ni diseño.

## Por qué importa

Demuestra que un editor vocal serio (afinación nota por nota, armonías, mezcla, exportación WAV) funciona dentro de una pestaña del navegador. Es justo el camino del motor de estudio.

## Ideas que adoptamos

| idea | dónde entra |
| --- | --- |
| Modo simple con dos controles: **Nivel** (qué tan fuerte encaja la nota) y **Suavidad** (cuánto vibrato natural sobrevive), encima de los controles detallados | AFINAR, inspector |
| Doble clic en una nota para dar forma a su curva de tono con **puntos de control** | AFINAR, editor de notas (pendiente) |
| Por nota: formante hasta una octava, mover en el tiempo, estirar, agregar, profundizar o quitar vibrato | AFINAR, editor de notas |
| Tonalidad y notas detectadas solas al importar, con **desvío de afinación respecto de La 440** | AFINAR: fija la referencia de La automáticamente |
| Efectos por nota (EQ, compresor, reverb, delay) además de en toda la voz | MEZCLA, fase posterior |
| **Grabar en el navegador** a 24 bits con cancelación de eco, supresión de ruido y control automático de ganancia **apagados**, contador previo, medidor con aviso de recorte, varias tomas y compensación de latencia por micrófono | Sesión del cliente (material de entrenamiento) y tomas sobre una pista |
| Armonías rápidas con un interruptor: tercera, quinta y octava **diatónicas**, que heredan el vibrato y el movimiento de la voz original | COROS, modo rápido |
| Exportar MIDI en modo limpio (quita fragmentos, une vecinas casi iguales, corrige octavas sueltas, cuantiza opcional) | AFINAR, exportar |
| La sesión se guarda sola | Persistencia (en la base del motor, nunca en el navegador, por los datos de clientes) |
| Asistente que configura desde una descripción ("cálido, afinación suave, Mi menor") | Asistente de MEZCLA y AFINAR |
| Presets vocales de partida | Presets por género de Alex |

## Lo que no tomamos

Generador de banda, video y música por IA: fuera del propósito del motor.
