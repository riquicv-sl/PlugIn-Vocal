# Arquitectura: plugin vocal todo en uno (nombre de trabajo pendiente)

Reconstruye, para uso propio, lo mejor de ocho mapas: iZotope Nectar (asistente y mezcla vocal), Waves (Clarity, Sync Vx, Harmony, Tune, Vocal Rider, Key Detector), Voice.ai (cambio de voz en vivo), Controlla (clonar, swap, coros, voz a instrumento), ElevenLabs (diseño de voz por prompt, limpieza, transcripción), Synchro Arts (alinear, afinar, dobles), Adobe Podcast (mejorar la voz) y LANDR (cadena vocal, ReHance).
Fecha: 2026-11-21

## Qué hace el plugin (ocho módulos)

| módulo | qué hace | viene de | tiempo real u offline |
| --- | --- | --- | --- |
| LIMPIAR | ruido, eco de sala, filtración de instrumentos, de-esser, control de respiraciones; protege risas y sonidos no verbales | Adobe Enhance, LANDR ReHance, ElevenLabs Isolator, Waves Clarity Vx y DeBreath | modo rápido en tiempo real + modo profundo offline |
| AFINAR | detección de notas, editor de notas, macro por escala, formantes; y modo automático en vivo | RePitch, VoxTune | editor offline + modo en vivo |
| SINCRONIZAR | alinear dobles y armonías a una guía en tiempo y afinación, tightness, sync points, zonas protegidas | VocAlign | offline |
| CLONAR | clon rápido y entrenado de voces con permiso verificado, blend de dos voces, swap; **ESTILO**: copia vibrato, ataques y tendencia rítmica del cantante sin copiar sus errores; **modo cliente** | Controlla, ElevenLabs, RVC, investigación de estilo (Vevo, TCSinger) | offline |
| COROS | dobles naturales, armonías por escala con pitch, formante, paneo y retardo por voz, coristas que siguen la principal, hasta 32 voces con timbres distintos | Revoice Doubler, Controlla Choir Studio, Waves Harmony, Nectar Backer | armonías simples en tiempo real; coro con timbres IA offline |
| MEZCLA | asistente que escucha la voz y propone una cadena (EQ, compresión, de-esser, saturación, reverb); matching de tono y volumen desde una acapella de referencia; nivelación automática; supresión de resonancias; unmasking contra la pista; **channel strip analógico** con tres caracteres de consola (británico clásico, británico VCA, americano discreto: preamp, EQ y compresor) | iZotope Nectar, Waves Vocal Rider y Silk Vocal, LANDR VoxChain; emulaciones a partir de investigación AES/DAFx y código abierto (ver investigacion/emulaciones-analogicas.md) | tiempo real (el análisis es offline) |
| EN VIVO | cambiar la voz por IA en tiempo real para preescucha, ensayo, streaming y sonido a la sala (el cantante se monitorea con su voz original), con limpieza en el mismo flujo | Voice.ai Live Mode | tiempo real con unos 170 a 400 ms de latencia según el motor |
| VOZ POR PROMPT | crear un timbre nuevo desde una descripción ("tenor cálido con aire, estilo soul") y hacerlo cantar sobre tu guía | ElevenLabs Voice Design + Controlla swap | offline, fase de investigación |

Pieza compartida por todos los módulos: la **tonalidad de la sesión**, detectada una vez (o puesta a mano) y leída por AFINAR, COROS y EN VIVO, como hace Key Detector de Waves.

Extras baratos porque reutilizan motores: separar stems (para sacar la voz de una mezcla), cadena vocal EQ/comp/saturación/reverb, transcripción de letra con tiempos.

## La decisión más importante: plugin liviano + motor aparte

Un plugin que carga modelos de IA de varios GB dentro del DAW lo vuelve lento y, si el modelo falla, se cae la sesión entera. Por eso son dos programas:

1. **El plugin** (C++, JUCE): interfaz, edición de notas y tiempos, DSP en tiempo real y **redes pequeñas en tiempo real** (por ejemplo la limpieza rápida, con ONNX Runtime en CPU, como hace Clarity Vx Pro). Nunca corre redes grandes.
2. **El motor** (Python, PyTorch/ONNX): una app en segundo plano en la misma computadora (o en otra con GPU en la red local, o en la nube para entrenar). El plugin le manda audio y recibe el resultado.

Así el DAW sigue estable, el motor se actualiza sin tocar el plugin, y el entrenamiento de voces puede ir a una GPU alquilada solo cuando haga falta.

## Stack

| capa | elección | por qué |
| --- | --- | --- |
| plugin | JUCE 8 (C++), VST3 primero; AU y AAX después desde el mismo código | una base de código para Mac y Windows; revisar su licencia de JUCE (gratis para uso personal y proyectos pequeños, AGPL o comercial si se distribuye) |
| SDK VST3 | Steinberg VST 3.8+ | licencia MIT desde la 3.8: sin cuotas ni contratos; el logo VST es opcional y tiene sus propias reglas |
| integración con el DAW | fase 1: arrastrar clip o "capturar" (como Melodyne sin ARA); fase 2: ARA2 | ARA da acceso al clip completo sin grabar en tiempo real; su SDK es público, pero no todos los DAW lo soportan (hasta donde sé, Ableton Live no lo soporta: ahí el flujo será siempre por captura); verificar en cada DAW |
| AU (Mac) | fase 2 | es una opción de compilación en JUCE, no una reescritura; necesario para Logic Pro, que no carga VST3 |
| AAX (Pro Tools) | fase 3 | exige cuenta de desarrollador de Avid, su SDK y firma con PACE (iLok) antes de que Pro Tools lo cargue |
| DSP en C++ | Signalsmith Stretch (time-stretch y pitch-shift, MIT); filtros propios para de-esser y cadena | calidad alta, licencia permisiva |
| emulación analógica | chowdsp_wdf (EQ y preamps por circuito), compresores de caja gris según Giannoulis et al. (JAES 2012), redes recurrentes pequeñas para saturación de transformador; Airwindows (MIT) como referencia de estudio | métodos publicados y probados en tiempo real; todo corre dentro del plugin, sin el motor de IA |
| detección de pitch | RMVPE para clonación (el que recomienda RVC); CREPE o pYIN para el editor de AFINAR; YIN ligero en el plugin para el modo en vivo | cada uso con el detector que mejor resultado da |
| motor | Python 3.11 + FastAPI + PyTorch, empaquetado como app de fondo para cada sistema (PyInstaller o similar) | todo el ecosistema de modelos de voz está en Python |
| aceleración | Mac Apple Silicon: PyTorch MPS / Core ML. Windows con NVIDIA: CUDA. Windows sin NVIDIA: ONNX Runtime con DirectML, o CPU | cada modelo se exporta a ONNX cuando se puede, para correr igual en ambos sistemas |
| limpieza | DeepFilterNet (ruido), modelo de dereverb abierto, separación con Demucs o BS-RoFormer para filtración | modelos abiertos maduros; verificar licencia de cada checkpoint |
| clonación y swap | RVC v2 (licencia MIT) como base, entrenable con 10 a 50 min; Seed-VC para clon rápido solo tras verificar su licencia (repositorio archivado); Vevo solo para estudio (licencia no comercial) | cada motor tiene su licencia registrada en la base; los proyectos de clientes solo aceptan motores comerciales |
| coros | armonizador por escala (DSP) + swap de cada voz a un timbre distinto + desfase humano de tiempo y pitch | combina Revoice y Choir Studio sin generar desde cero |
| voz por prompt | fase R&D: texto -> embedding de hablante, decodificado por el motor de swap; plan B práctico: blend guiado de voces con consentimiento | no hay hoy un modelo abierto maduro de "describe y canta" |
| transcripción | Whisper (word timestamps) | letra con tiempos para alinear y para swap de letra futuro |
| base de datos | SQLite local en el motor | un solo usuario; sin servidor, sin cuentas, sin pagos |
| archivos | carpeta local del motor (audio de trabajo y modelos), **cifrada** para material y modelos de clientes | la voz es un dato personal sensible; nada sale de tu máquina salvo que entrenes en la nube, y en ese caso se borra del servidor al terminar |
| entrenamiento pesado | GPU alquilada por hora (RunPod o Modal) bajo demanda | entrenar voces en una laptop toma horas o no es posible |
| comunicación plugin-motor | HTTP en localhost + WebSocket para progreso | simple, depurable |

Sin auth, sin pagos, sin email: es para uso propio. Si algún día se vende, se agregan con replica-backend.

## Plataformas y formatos

| fase | formato | Mac | Windows | DAWs que cubre |
| --- | --- | --- | --- | --- |
| 1 | VST3 + standalone | sí (Apple Silicon e Intel, binario universal) | sí (x64) | Ableton Live, Cubase, Studio One, Reaper, FL Studio, Bitwig, entre otros |
| 2 | AU | sí | n/a | Logic Pro y GarageBand (solo cargan AU) |
| 3 | AAX | sí | sí | Pro Tools |

Lo que exige cada sistema:
- Mac: firmar y notarizar el plugin y el motor con una cuenta de Apple Developer (pago anual) para que se abran sin bloqueos; en tu propia Mac se puede autorizar a mano mientras desarrollas.
- Windows: funciona sin firma, pero Windows SmartScreen avisa; firmar con certificado de código cuando se distribuya.
- Compilación: GitHub Actions con máquinas Mac y Windows compila ambas versiones en cada cambio, así nunca se rompe una sin que lo notes.
- Pruebas: pluginval (validador abierto de plugins) en ambos sistemas antes de cada versión.
- Instalador: .pkg en Mac (plugin + motor), instalador .exe en Windows (Inno Setup).

## Schema

Tablas: 13. Acceso: un solo usuario local; el motor solo escucha en 127.0.0.1 (o en la red local con token si usas otra máquina). Ver `schema.sql`.

Reglas duras:
- No se puede crear ni usar un modelo de voz sin un registro de consentimiento (la persona dueña de la voz, fecha, alcance). Es una restricción en la base, no un aviso en pantalla.
- Cada trabajo guarda los parámetros exactos y la versión del modelo, para poder repetir un render idéntico.
- Una voz solo se crea si su permiso está **verificado** (frase al azar grabada por el dueño); revocar el permiso desactiva sus voces al instante.
- Un proyecto de cliente no puede usar un motor sin licencia comercial.
- Al cerrar un proyecto de cliente, su modelo se borra o se entrega según lo firmado.
- Un proyecto de cliente exige licencia **verificada** con uso comercial del modelo y de la salida; las voces pueden bloquearse; todo audio con voz clonada lleva marca de agua inaudible.
- Todo esto está probado en `modulos/prueba_schema.py`.

## API (motor local)

| método ruta | hace | entrada | salida | módulo |
| --- | --- | --- | --- | --- |
| GET /health | estado del motor y GPU disponible | | versión, dispositivo | todos |
| POST /assets | sube un clip desde el plugin | WAV + nombre de pista | asset_id, duración | todos |
| POST /analyze/pitch | notas y curva de pitch | asset_id | notas[], f0[] | AFINAR, SINCRONIZAR |
| POST /analyze/transcribe | letra con tiempos | asset_id, idioma | palabras[] | SINCRONIZAR, futuro |
| POST /jobs/clean | limpiar | asset_id, ruido, eco, filtración, proteger_no_verbales | job_id | LIMPIAR |
| POST /jobs/tune | render de afinación | asset_id, ediciones de notas, escala, formante | job_id | AFINAR |
| POST /jobs/align | alinear dobles a guía | guía, dubs[], tightness, pitch_match, sync_points[], zonas[] | job_id | SINCRONIZAR |
| POST /jobs/swap | cambiar voz | asset_id, voice_id, transposición | job_id | CLONAR |
| POST /jobs/choir | coro | asset_id, tonalidad, voces por cuerda, timbres[], humanización | job_id (varios outputs) | COROS |
| POST /jobs/stems | separar | asset_id, stems[] | job_id | extra |
| POST /voices | crear modelo de voz | nombre, assets[], tipo (instant/trained), consent_id | voice_id | CLONAR |
| POST /voices/blend | mezclar dos voces | voice_a, voice_b, peso | voice_id | CLONAR |
| POST /voices/design | voz desde prompt | descripción, semilla | 3 previews -> voice_id | VOZ POR PROMPT |
| POST /consents | registrar permiso | persona, alcance, archivo firmado, retención | consent_id | CLONAR |
| POST /consents/:id/verify | verificar al dueño | grabación de la frase al azar | verificado o no | CLONAR |
| POST /consents/:id/revoke | revocar permiso | | voces desactivadas | CLONAR |
| POST /style-profiles | medir el estilo de un cantante | voice_id, assets[] | perfil | CLONAR |
| POST /clients | abrir proyecto de cliente | nombre, consent_id, canciones | project_id | CLONAR |
| POST /clients/:id/close | cerrar proyecto | | modelo borrado o entregado | CLONAR |
| POST /analyze/key | tonalidad de la sesión | asset_id | raíz, escala, confianza | todos |
| GET /jobs/:id | estado y resultados | | estado, outputs[] | todos |
| WS /jobs/:id/progress | progreso en vivo | | % y etapa | todos |

Trabajos en segundo plano: cola de un solo worker por GPU; entrenamiento de voz enviado a la GPU en la nube y descargado al terminar; limpieza semanal de audios de trabajo sin uso.

## Regla global: modo Grabación y modo Mezcla

Como en Nectar, todo el plugin tiene dos modos. **Grabación:** latencia mínima para cantar monitoreándose; los procesos usan versiones sin anticipación y lo que necesita mucha latencia (respiraciones, limpieza profunda, timbres IA) se desactiva o queda para render. **Mezcla:** máxima calidad con anticipación; la latencia se informa al DAW para que la compense.

## Reglas tomadas de VoiceStudio

- El motor **nunca** cambia un modelo por otro en silencio: si el elegido no sirve, se detiene y avisa.
- Cada modelo grande corre en su propio proceso; si uno falla, el motor sigue.
- API local y servidor MCP opcional para automatizar el motor.
- Ver `investigacion/lecciones-voicestudio.md`.

## Las partes que muerden

- Latencia en vivo, dos niveles: AFINAR en vivo es DSP y debe quedarse bajo ~10 ms. EN VIVO usa IA: las cifras publicadas de los motores abiertos son de unos 170 ms (RVC) a 400 ms (Seed-VC), demasiado para que el cantante se monitoree; sirve para preescucha, ensayo, streaming y para enviar a la sala mientras el cantante monitorea su voz original. Bajarla es tarea de investigación (ver modulos/clonar.md).
- EN VIVO sin tumbar el DAW: el audio viaja del plugin al motor por memoria compartida en bloques pequeños (no por HTTP), con un búfer de seguridad; si el motor no responde a tiempo, el plugin deja pasar la voz original en lugar de cortar o crujir.
- Sample rate: el DAW puede ir a 44.1, 48 o 96 kHz y cada modelo espera el suyo; convertir al entrar y al salir, sin perder sincronía de muestras.
- Sincronía con el DAW: cada resultado debe volver con la misma posición en la línea de tiempo y la misma duración (salvo SINCRONIZAR, que cambia tiempos a propósito).
- Artefactos: la conversión de voz sufre con reverb impresa y respiraciones; LIMPIAR siempre va antes que CLONAR y COROS.
- Tamaño de modelos: varios GB; el motor los carga bajo demanda y descarga los que no usa.
- Estado del plugin: guardar en la sesión del DAW las ediciones de notas y los IDs de los trabajos para reabrir el proyecto igual.
- Marcas: las emulaciones no usan los nombres Neve, SSL ni API en la interfaz ni en presets; nombres neutros por carácter.
- Licencias: cada modelo y checkpoint abierto tiene su licencia, registrada en la tabla `model_licenses`; trabajar con clientes que pagan es uso comercial, aunque el plugin no se venda.
- Privacidad: la voz del cliente es un dato personal sensible; material y modelos cifrados, borrado al cerrar el proyecto si así se firmó.
- Compensación de ganancia y procesos por bloques: todo cálculo de nivel debe ser fijo o suavizado, nunca recalculado por bloque de audio (causa bombeo); probado en `consola_nolineal.py`.
- Consentimiento: la voz de otra persona solo con permiso escrito; la base lo exige.

## Orden de construcción

Ver `plan-rapido.md`. Resumen:

0. **Motor de estudio primero (4 a 8 semanas):** aplicación sencilla con el flujo de clientes completo (sesión con permiso y verificación, revisión del material, entrenamiento RVC, estilo, conversión, exportar WAV alineado). Ya sirve para trabajar.
1. **Rebanada vertical del plugin:** VST3 mínimo en Mac y Windows que captura un clip, lo manda al motor y devuelve el resultado.
2. **AFINAR** (rejilla de escalas con cinco estados por nota) y **SINCRONIZAR**.
3. **LIMPIAR** rápido dentro del plugin; profundo en el motor.
4. **CLONAR y ESTILO** dentro del plugin (el motor ya existe).
5. **COROS** y **MEZCLA** (cadena vocal, consola).
6. **EN VIVO** (medir latencia real primero) y **VOZ POR PROMPT** (investigación).
7. **AU** (Logic) y **ARA2**; luego **AAX**.

Cada paso pasa `modulos/correr_pruebas.py` antes de seguir.

Tamaño honesto: el motor de estudio en semanas; el plugin completo hasta el paso 5, entre 6 y 12 meses con ayuda de IA. VOZ POR PROMPT es investigación y su calidad no está garantizada.
