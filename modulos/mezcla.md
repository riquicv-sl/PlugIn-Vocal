# Módulo MEZCLA: la cadena vocal

Base: el manual de iZotope Nectar 2 (diez procesos para voz en una sola cadena), más lo ya especificado: el asistente y el matching de referencia de Nectar 4, el carácter de consola (`mezcla-consola.md`) y la investigación de emulaciones. Uso propio; textos, presets y nombres propios.

## 1. Estructura

- **Cadena reordenable:** los procesos se arrastran para cambiar el orden de la señal.
- **Vista general y vista avanzada:** la general muestra los 2 o 3 controles que más importan de cada proceso; la avanzada, todo con sus medidores.
- **Modo Grabación y modo Mezcla (global para todo el plugin):** grabación = latencia mínima para cantar con monitoreo, con dinámica un poco menos transparente; mezcla = máxima calidad con anticipación (lookahead) y más latencia, compensada por el DAW. Afecta compuerta, de-esser, compresores, limitador, afinación y armonías. Esta idea se vuelve regla de arquitectura para todo el plugin.
- **Historial con 4 memorias (A, B, C, D):** cada cambio queda en una lista; se puede volver a cualquier punto y comparar hasta cuatro versiones; se guarda al cerrar.
- **Presets por género:** escritos por nosotros, incluidos géneros latinos y andinos que Nectar no trae (salsa, cumbia, bachata, pasillo, sanjuanito, balada, reguetón), además de voz hablada y podcast.

## 2. Procesos

| proceso | lo esencial | detalle a copiar |
| --- | --- | --- |
| **EQ** | 8 nodos con analizador | tipos: Butterworth plano, de pared (elíptico), estante "vintage" con su caída complementaria (estilo pasivo clásico), estante resonante, campana vintage asimétrica (más estrecha al cortar que al subir), Baxandall graves y agudos con frecuencia libre. **Lupa:** con Alt se escucha solo la zona bajo el cursor; doble clic crea un nodo ahí. Tabla de valores, nodos agrupables |
| **Compresores** | uno o dos en paralelo | modos Digital (transparente), Vintage (dependiente del programa), Óptico (4:1 fijo, ataque 1 a 100 ms, release 40 a 200 ms), Estado sólido (VCA, 4:1 a 12:1, muy rápido); detección pico o RMS; ganancia automática para comparar sin engañarse por volumen; el segundo compresor con estantes propios (truco "Motown"); curva dinámica con nodos y traza de reducción |
| **De-esser** | independiente del nivel | compara la energía sobre la frecuencia de corte (2.5 kHz por defecto) con la de toda la señal y baja **toda** la señal un instante; así la "s" se trata igual cantada suave o fuerte y no suena a ceceo; botón para oír solo las eses |
| **Compuerta** | umbral, piso, ratio | con ratio menor que 1 se vuelve expansor hacia arriba (sube lo bajo y da cuerpo); piso para conservar algo de ambiente; pico o RMS |
| **Saturación** | cantidad y mezcla | modos Cinta (impares, pendiente corta), Válvula (pares e impares), Cálido (solo pares), Transistor (impares con grano), Retro (impares agresivos); estante de agudos **solo sobre la señal saturada** para que las eses no se vuelvan ásperas; resaltado de dónde aparecen los armónicos |
| **Afinación** | ver `afinar.md` | |
| **Armonías** | ver `coros.md` | de Nectar se agrega: variación de tono y de tiempo por voz (reduce cancelaciones de fase), corrección de -100% (más desafinado, efecto) a +100%, pad X/Y con modos paneo/nivel y tono/retardo, solo armonías (para usar en un auxiliar), estantes propios para las voces agregadas |
| **Reverb de placa** | predelay, decaimiento, ancho, saturación, cortes | Nectar usa un método híbrido: convolución para las primeras reflexiones y algoritmo para la cola, lo que permite mover el decaimiento en tiempo real y gasta menos CPU. Nosotros: placa algorítmica basada en el diseño publicado por Dattorro (JAES 1997) y, si se mide una placa real, primeras reflexiones por convolución propia. Gráfico de decaimiento |
| **Efectos** | pedalera vocal | Overdrive, Diezmar (baja resolución), Phaser, Flanger, Chorus, Eco, Stutter (repeticiones rítmicas); en serie o en paralelo; sincronía con el tempo |
| **Delay** | digital, cinta, analógico | control de "desgaste" de cada repetición, ancho 0 a 200%, realimentación, cortes, modulación del tiempo, gráfico de decaimiento |
| **Limitador** | umbral y margen | |
| **Respiraciones** | detecta respiraciones por su estructura armónica, no por volumen | modo **Objetivo** (por defecto): solo baja las respiraciones que superan un nivel, hasta ese nivel, y deja intactas las suaves; modo **Ganancia**: baja todas lo mismo; sensibilidad; oír solo respiraciones. Necesita latencia: en modo Grabación se desactiva o pasa a render |

## 3. Medición

Medidores de entrada y salida pico, RMS o ambos, con retención de picos e indicador de recorte; analizador de espectro lineal, por tercios de octava o por bandas críticas; traza de reducción de ganancia en cada proceso dinámico.

## 4. Lo que va más allá de Nectar 2

- **Asistente** (de Nectar 4): escucha la voz y propone la cadena completa.
- **Matching** de tono y volumen desde una acapella de referencia.
- **Carácter de consola** como etapa de entrada (variación por instancia, grupos).
- **Afinación y armonías** con la rejilla de escalas compartida y cinco estados por nota.
- Sin ReWire: la edición offline usa ARA o captura de clip.

## 5. Pruebas

`mezcla_dinamica.py` pasa 12 pruebas: el de-esser reduce lo mismo a 1%, 10% y 100% de volumen y no actúa en voz normal; el modo Objetivo de respiraciones deja las suaves y baja las fuertes hasta el objetivo, el modo Ganancia baja todas; la compuerta respeta el piso y con ratio menor que 1 sube lo bajo; la mezcla paralela funciona con uno y con dos compresores.
