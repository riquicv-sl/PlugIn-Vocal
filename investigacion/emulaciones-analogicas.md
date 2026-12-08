# Investigación: emulación de channel strips analógicos (estilo Neve, SSL y API)

Para: módulo MEZCLA del plugin vocal (uso propio)
Fecha: 2026-11-21

## Cómo se emula hardware analógico (tres caminos)

La literatura distingue tres enfoques: caja blanca, caja gris y caja negra (Wright, Damskägg y Välimäki, DAFx 2019).

| enfoque | qué es | ventaja | costo | sirve para |
| --- | --- | --- | --- | --- |
| Caja blanca (circuito) | simular el esquemático componente por componente, sobre todo con Wave Digital Filters (WDF) | fiel y explicable; las perillas se comportan como las reales | mucho trabajo por circuito; exige el esquemático y los valores de componentes | ecualizadores (incluidos los de inductor), preamps, transformadores |
| Caja gris | modelo digital "de manual" (p. ej. un compresor de libro) con partes ajustadas a mediciones del equipo | rápido, estable, controlable | menos fiel en los extremos | compresores (VCA, FET, óptico) |
| Caja negra (red neuronal) | entrenar una red con el audio que entra y sale del equipo real | captura la "magia" sin entender el circuito; pocos minutos de audio bastan | necesitas el equipo real (o grabaciones medidas) y las perillas son difíciles de modelar | saturación de preamp y transformador, color general |

Recomendación para el plugin: caja blanca para los EQ, caja gris para los compresores, y caja negra o funciones de saturación ligeras para el "color" de cada consola.

## Lecturas clave (AES, DAFx y afines)

| tema | referencia | por qué leerla |
| --- | --- | --- |
| Compresores | Giannoulis, Massberg y Reiss, "Digital Dynamic Range Compressor Design: A Tutorial and Analysis", JAES vol. 60 n.º 6, 2012 | la base: detector de nivel, curva con knee, ataque y release; recomienda diseños feed-forward por estables y predecibles; trae código y audios |
| Compresores automáticos | Giannoulis, Massberg y Reiss, "Parameter Automation in a Dynamic Range Compressor", JAES | cómo ajustar el compresor solo (sirve al asistente de MEZCLA) |
| Compresores (tiempos) | F. Floru, "Attack and Release Time Constants in RMS-Based Feedback Compressors", JAES vol. 47, 1999 | cómo se comportan los compresores de realimentación clásicos |
| Compresor por caja gris | Wright y Välimäki, "Grey-box modelling of dynamic range compression", DAFx 20in22 | modelar un compresor real midiendo su audio |
| WDF (teoría) | A. Fettweis, "Wave Digital Filters: Theory and Practice", Proc. IEEE, 1986 | el origen del método |
| WDF (audio) | K. J. Werner, tesis doctoral "Virtual Analog Modeling of Audio Circuitry Using Wave Digital Filters", Stanford, 2016 | el manual moderno para circuitos de audio, incluidos los no lineales |
| WDF con op-amps | Werner et al., "Wave Digital Filter Modeling of Circuits with Operational Amplifiers", EUSIPCO 2016 | clave para EQ con op-amps (SSL, API) |
| Librería WDF | Rest, Dunkel, Werner y Smith, "RT-WDF", DAFx-16 | librería C++ abierta, compatible con JUCE |
| Librería WDF | J. Chowdhury, "chowdsp_wdf: An Advanced C++ Library for Wave Digital Circuit Modelling", 2022 | la opción práctica para el plugin: cabecera única, C++, SIMD |
| Caso real de EQ pasivo | tesis UPF "Pultec EQP-1A Modeling with Wave Digital Filters", 2023 (Zenodo) | ejemplo completo: esquemático, LTSpice, Python y plugin VST3 con JUCE y chowdsp_wdf |
| Redes neuronales | Wright, Damskägg y Välimäki, "Real-time black-box modelling with recurrent neural networks", DAFx-19 | una red recurrente pequeña iguala a WaveNet con mucha menos CPU; plugin JUCE de ejemplo |
| Redes neuronales | Wright et al., "Real-Time Guitar Amplifier Emulation with Deep Learning", Applied Sciences, 2020 | tres minutos de audio bastan para entrenar |
| Función de pérdida | Wright y Välimäki, "Perceptual loss function for neural modeling of audio systems", ICASSP 2020 | entrenar para que suene igual, no solo para que la onda sea igual |
| Libro de referencia | U. Zölzer (ed.), DAFX: Digital Audio Effects, Wiley | capítulos de procesamiento no lineal y dinámica |

## Código abierto para estudiar

| proyecto | licencia | qué enseña |
| --- | --- | --- |
| Airwindows (Chris Johnson): Channel, Console, EveryConsole, ConsoleLA | MIT | sus Channel ofrecen un selector Neve, API y SSL hecho con un paso alto entrelazado y un clipper de pendiente; la familia Console separa codificación por canal y decodificación en el bus; todo en código simple y legible |
| chowdsp_wdf | BSD (revisar) | bloques WDF en C++ listos para JUCE |
| RT-WDF | abierta (revisar) | WDF con topologías arbitrarias y varias no linealidades |
| Código del tutorial de compresores de Reiss (Queen Mary) | revisar | implementaciones de referencia de los diseños comparados en el paper |
| Modelos neuronales de Aalto y proyectos derivados (p. ej. GuitarML, Neural Amp Modeler) | varias, revisar | entrenamiento e inferencia en tiempo real |

Regla: estudiar y reutilizar código con licencia permisiva (MIT, BSD) citándolo; nunca copiar código de plugins comerciales ni desensamblarlos.

## Qué hace sonar a cada consola (lo que hay que modelar)

Resumen de conocimiento general de ingeniería; cada punto se verifica contra los esquemáticos y mediciones antes de modelar.

| carácter (nombre neutral) | consola de referencia | piezas que definen el sonido | método sugerido |
| --- | --- | --- | --- |
| Británico clásico | Neve serie 80 (módulos 1073/1084) | preamp clase A con transformadores de entrada y salida (saturación suave, armónicos pares, graves con cuerpo); EQ de inductor con frecuencias fijas por pasos | transformador por caja negra o WDF con núcleo no lineal; EQ por WDF |
| Británico VCA | SSL 4000 E/G | EQ paramétrico con op-amps (curvas distintas entre variantes E y G); compresor de canal y de bus por VCA, rápido y con "punch" | EQ por WDF con op-amps; compresor por caja gris |
| Americano discreto | API (preamp 312, EQ 550A/B) | op-amp discreto con transformador de salida, ataque marcado; EQ con Q proporcional (más estrecho cuanto más ganancia) | op-amp discreto por caja negra; EQ con Q proporcional, más simple de modelar |

## Caso de estudio: Waves NLS (Spike, Mike, Nevo)

- Los nombres no son variantes de marcas: son los nombres de los ingenieros dueños de cada consola, con su colaboración: Spike Stent (SSL 4000 G), Mike Hedges (EMI TG12345) y Yoad Nevo (Neve 5116 personalizada).
- Técnica que vale copiar: modelaron más de 100 canales individuales, cada uno con su propia variación, más el amplificador de suma del bus. El "sonido de consola" sale de muchos canales ligeramente distintos sumándose.
- Para el plugin: variación por instancia (cada canal un poco distinto, como el "Channel Variation" que otros ya imitan) y un bus de suma opcional.
- Lección de nombres: si se quiere un nombre con historia, que sea de una persona real que dio permiso o de un lugar; nunca un nombre parecido a la marca (p. ej. "Neeve"), porque eso sí puede confundir y traer problemas.

## Plan práctico

1. Empezar sin hardware: estudiar Airwindows Channel y Console (MIT) y el compresor del tutorial de Giannoulis; construir un channel strip propio con tres "caracteres".
2. EQ por circuito: modelar con chowdsp_wdf los EQ a partir de esquemáticos publicados, siguiendo el método de la tesis del Pultec (esquemático, LTSpice, Python, C++).
3. Color por medición: si hay acceso a consolas o módulos reales (por ejemplo en el estudio del IAVQ o de colegas), grabar barridos y unos minutos de material a distintos niveles de entrada y entrenar redes pequeñas, como en los trabajos de Aalto.
4. Validar a ciegas: comparar contra el hardware real o contra grabaciones de referencia con pruebas de escucha.

## Lo legal (importante)

- Modelar el comportamiento de un circuito está permitido; lo que no se puede usar son las marcas. Neve, SSL y API son marcas registradas: el plugin no las nombra en botones, presets ni publicidad. Se usan nombres neutros ("Británico clásico", etc.), como hace Airwindows con nombres como Dark, Rock o Punch.
- Waves paga licencias para usar los nombres oficiales; no hace falta para sonar parecido, solo para decir el nombre.
- Los esquemáticos que circulan públicamente sirven para estudiar; no copiar firmware, código ni presets de terceros.
- Para uso propio el riesgo es mínimo; si algún día se vende, revisar con un abogado de propiedad intelectual.
