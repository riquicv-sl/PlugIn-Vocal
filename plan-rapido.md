# Ruta corta: cómo no tardar años

La forma más rápida de llegar a algo útil es **no empezar por el plugin**.

## 1. Primero el motor de estudio (4 a 8 semanas con Claude Code)

Respaldo de la industria: Synchro Arts hizo Revoice Pro deliberadamente como programa y no como plugin, por la velocidad y porque permite procesos con varias entradas, vistas previas y más control. Empezar por un programa no es un atajo pobre: es la decisión que tomó el líder del sector.

Una aplicación de escritorio sencilla (Python, la misma que luego será el motor del plugin) que hace el flujo de clientes de punta a punta:

1. Sesión del cliente: permiso, frase de verificación, grabación guiada, revisión del material (`clonar_dataset.py`).
2. Entrenar su voz con RVC (licencia MIT), en tu GPU o una alquilada por horas.
3. Importar tu guía ya afinada (al principio con tu afinador de siempre).
3b. **Ruta A primero:** Match de la toma real del cliente contra tu guía (tiempo, tono y nivel), sin IA. Ruta B (clonación) solo para las frases que no se salven.
4. Trasplante de estilo (`estilo_cliente.py`) y conversión al timbre del cliente.
5. Exportar WAV alineado para arrastrar al DAW.

Con esto ya trabajas con clientes reales y empiezas a juntar experiencia y material de prueba.

## 2. Después, el plugin (por etapas)

1. VST3 mínimo que captura el clip y habla con el motor (la rebanada vertical).
2. AFINAR y SINCRONIZAR propios (ya especificados y con referencias probadas).
3. LIMPIAR rápido, MEZCLA y COROS.
4. AU, luego AAX.

## 3. Lo que ahorra tiempo de verdad

- **Reusar en lugar de inventar:** RVC para clonar, Demucs para separar, DeepFilterNet o RNNoise para limpiar, chowdsp_wdf y Airwindows para el color analógico, Signalsmith Stretch para tiempo y tono, JUCE para el plugin.
- **Especificaciones con pruebas:** cada módulo ya tiene su referencia en Python con pruebas; Claude Code traduce a C++ y verifica contra ellas.
- **Un banco de voces de prueba:** tus tomas, las de la banda y las de clientes que den permiso, para medir cada cambio.
