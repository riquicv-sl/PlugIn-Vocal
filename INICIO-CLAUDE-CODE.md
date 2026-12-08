# Inicio en Claude Code: plugin vocal todo en uno

Este paquete tiene todo lo necesario para empezar. Ábrelo como carpeta en Claude Code y pega el pedido de la sección 3.

## 1. Qué hay en el paquete

| ruta | contenido |
| --- | --- |
| `architecture.md` | arquitectura completa (plugin + motor), stack, API local, reglas |
| `schema.sql` | base de datos con reglas de permisos, licencias y privacidad |
| `plan-rapido.md` | ruta corta: motor de estudio primero |
| `auditoria.md` | errores ya corregidos y pendientes |
| `modulos/*.md` | especificación de cada módulo |
| `modulos/*.py` | código de referencia con pruebas (la verdad que el C++ debe igualar) |
| `modulos/correr_pruebas.py` | corre las 91 pruebas; debe quedar en verde siempre |
| `design/` | tokens de diseño y especificación de componentes |
| `investigacion/` | emulaciones analógicas, lecciones de VoiceStudio |
| `*/recon.md`, `*/features.csv` | estudio de las 8 empresas de referencia |

## 2. Reglas para el trabajo

1. Antes de cada cambio, leer la especificación del módulo y su código de referencia.
2. Ninguna fase avanza si `python3 modulos/correr_pruebas.py` no termina en verde.
3. Toda traducción a C++ se verifica contra los mismos números que la referencia en Python.
4. No copiar código AGPL ni de plugins comerciales; anotar la licencia de cada modelo en `model_licenses`.
5. Nunca usar en proyectos de clientes un modelo sin licencia comercial verificada (la base lo bloquea).
6. Sin nombres de marcas (Neve, SSL, API, VocAlign, etc.) en la interfaz ni en presets.
7. Español en la interfaz; sin guiones largos en los textos.

## 3. Primer pedido (copiar y pegar)

```text
Lee INICIO-CLAUDE-CODE.md, architecture.md, plan-rapido.md, schema.sql y los archivos de modulos/.
Construye la fase 0: el motor de estudio, una app de escritorio en Python 3.11 (FastAPI + una interfaz simple)
para Mac (Apple Silicon) y Windows, que haga:
1) registrar el permiso de un cliente y verificar su voz con una frase al azar (reglas de schema.sql);
2) revisar y cortar el material de entrenamiento (usa modulos/clonar_dataset.py);
3) Ruta A: alinear la toma del cliente a mi guía en tiempo, tono y nivel (usa modulos/sincronizar_dtw.py);
4) entrenar la voz del cliente con RVC v2 (verifica antes la licencia del modelo base) y convertir mi guía;
5) aplicar el estilo del cliente antes de convertir (usa modulos/estilo_cliente.py);
6) exportar WAV alineado, con marca de agua si hubo voz clonada.
Empieza proponiendo la estructura de carpetas y un plan por pasos; corre modulos/correr_pruebas.py
antes y después de cada paso.
```

## 4. Después de la fase 0

Seguir `plan-rapido.md`: rebanada vertical del plugin VST3 (JUCE, CMake, GitHub Actions con Mac y Windows, pluginval), luego Afinar y Sincronizar en C++.
