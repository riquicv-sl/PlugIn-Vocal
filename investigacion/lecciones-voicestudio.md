# Lecciones de VoiceStudio para nuestro proyecto

Fuente: el sitio y la documentación de VoiceStudio (voicestudio.sh). Es una app de voz **hablada** (clonar, diseñar, doblar, transcribir, narrar), no de canto ni plugin. Su código es AGPL-3.0: se estudian sus **ideas**, no se copia su código.

## Lo que adoptamos (ya aplicado)

| idea de VoiceStudio | cómo queda en nuestro proyecto |
| --- | --- |
| Las licencias de la app no cubren los modelos; uso comercial del modelo, uso comercial de lo que produce y redistribución son **permisos distintos** | `model_licenses` guarda los tres permisos por separado, con evidencia, revisión y fecha |
| "No verificado" no es permiso ni prohibición | un proyecto de cliente solo acepta motores con licencia **verificada** (regla probada) |
| El perfil de voz guarda referencia, transcripción, estilo y semilla | `voices` suma transcripción de referencia y semilla: el mismo pedido da el mismo resultado |
| Perfiles que se bloquean, importan y exportan, con consentimiento gestionado | bloqueo de voces (regla probada); exportar e importar con su permiso, ya previsto |
| Marca de agua inaudible con detección y atribución | todo audio con voz clonada (Ruta B) lleva marca de agua inaudible; tabla `output_watermarks` |
| Rechazar un motor incompatible **en vez de cambiarlo en silencio** | regla de arquitectura: el motor nunca sustituye un modelo por otro sin avisar (rompería permisos, licencias y calidad) |
| Motor en un **proceso aparte** para que un fallo no tumbe todo | ya era nuestra arquitectura (plugin y motor separados); se extiende: cada modelo grande en su propio proceso |
| API local compatible con estándares y servidor MCP | el motor expondrá una API local; un servidor MCP permitiría que Claude maneje el motor (por ejemplo, preparar la sesión de un cliente) |
| Trabajadores distribuidos: mandar trabajos a otras GPU | entrenamientos a una GPU de la red local o alquilada, con la misma cola |
| Rutas de hardware: MLX nativo en Apple Silicon, versiones cuantizadas para CPU | el motor tendrá ruta Apple (MLX o Core ML), CUDA y CPU |
| Normas de uso: clonar solo con consentimiento; suplantación y fraude prohibidos | ya exigido por la base (permiso verificado) |

## Lo que no nos sirve directamente

- Sus motores son de texto a voz; ninguno convierte voz cantada.
- El modelo por defecto (OmniVoice) tiene pesos no comerciales: no sirve para trabajos con clientes.

## Uso práctico para ti, ya mismo

- Transcribir letras localmente.
- Probar el diseño de voces por descripción (en voz hablada) para entender cómo debería sentirse nuestro módulo VOZ POR PROMPT.
