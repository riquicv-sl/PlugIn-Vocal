# Informe de Auditoría Técnica — PlugIn-Vocal

**Auditor:** Qwen — Ingeniero de Software de Audio Principal / Especialista DSP-UI
**Fecha:** 09 de diciembre de 2026
**Repositorio:** https://github.com/riquicv-sl/PlugIn-Vocal
**Alcance:** Arquitectura, código de referencia DSP (Python), modelo de datos y seguridad (SQL), sistema de diseño UI/UX (tokens + componentes). El código C++/JUCE del plugin aún no está subido; esta auditoría cubre lo existente y establece los requisitos para la fase de implementación.

---

## 1. Resumen Ejecutivo

El proyecto ha madurado de forma notable. La documentación técnica es superior al promedio de repositorios de plugins de audio de código abierto: el código de referencia en Python (`modulos/*.py`) demuestra una comprensión profunda de DSP vocal (PCHIP, DTW con ventana de Sakoe-Chiba, SmartPitch por tramo, compensación de ganancia calibrada) y el `schema.sql` implementa un modelo legal-técnico de consentimiento y licencias que no se observa en productos comerciales.

Sin embargo, la auditoría detecta **3 hallazgos críticos de bloqueo** (licencia JUCE vs. uso comercial, inconsistencia documental en la comunicación plugin-motor, ausencia de CLAP) y **varias advertencias de diseño UI** (falta de `skew factor` logarítmico, especificación HiDPI implícita, herramienta de contraste prometida pero ausente). El núcleo DSP es sólido; el riesgo está en la capa de integración C++ que aún no existe y en la viabilidad legal de distribución.

**Calificación global ponderada: 7.4 / 10** (Arquitectura sólida y madura; pendiente la resolución de licencias y la traducción fiel al hilo de audio C++).

---

## 2. Ficha Técnica

| Parámetro | Estado | Evaluación |
|---|---|---|
| Framework de audio | JUCE 8 (C++) — planificado, sin código | 🟡 Documentado |
| Motor de IA | Python 3.11 + FastAPI + PyTorch/ONNX | 🟢 Correcto (offline) |
| Tiempo real en plugin | ONNX Runtime (redes pequeñas) + memoria compartida | 🟢 Corregido respecto a v1 |
| Formatos | VST3 → AU → AAX | 🟡 CLAP ausente |
| Sistema de build | CMake + GitHub Actions (Mac/Win) + pluginval | 🟢 Buenas prácticas |
| Código de referencia DSP | 11 archivos, 109 pruebas | 🟢 Excelente |
| Modelo de datos/seguridad | `schema.sql` (13 tablas, triggers) | 🟢 Excepcional |
| Sistema de diseño UI | `tokens.json` + `components.md` | 🟢 Profesional |
| Licencia de distribución | JUCE AGPL vs. uso comercial con clientes | 🔴 CRÍTICO |

---

## 3. Tabla de Calificaciones por Módulo

| Módulo | Peso | Calificación | Veredicto |
|---|---|---|---|
| Arquitectura y Build | 15% | 7.5 / 10 | 🟢 Decisión plugin+motor correcta; 🟡 inconsistencia documental |
| DSP / Audio Thread | 30% | 8.5 / 10 | 🟢 Referencia de alta calidad; 🟡 pendiente traducción a C++ |
| Gestión de Estado | 15% | 6.0 / 10 | 🟡 Bypass y resample documentados; interpolación de parámetros no especificada |
| UI / UX | 20% | 7.0 / 10 | 🟢 Tokens y componentes excelentes; 🟡 falta skew log, HiDPI explícito |
| Compatibilidad de Formatos | 10% | 6.0 / 10 | 🟡 VST3/AU/AAX bien; 🔴 CLAP ausente; buffer size no documentado |
| Seguridad y Licencias | 10% | 7.0 / 10 | 🟢 Modelo legal excepcional; 🔴 JUCE/chowdsp AGPL-GPL vs. comercial |
| **Global ponderado** | 100% | **7.4 / 10** | 🟢 Viable con correcciones |

---

## 4. Hallazgos Críticos (Bloqueantes)

### 🔴 Crítico 1 — Contradicción de Licencia JUCE frente al "modo cliente"

**Evidencia:** `architecture.md` (tabla Stack) declara:
> "revisar su licencia de JUCE (gratis para uso personal y proyectos pequeños, AGPL o comercial si se distribuye)"

y en *Reglas duras* y `schema.sql` se define explícitamente el **uso comercial con clientes que pagan** (`client_projects`, trigger `client_jobs_commercial_only`).

**Análisis:** La afirmación "gratis para uso personal y proyectos pequeños" es jurídicamente inexacta. JUCE se licencia bajo **AGPLv3 o comercial**. El AGPLv3 exige que, si el plugin se distribuye o se usa para ofrecer un servicio a terceros (lo que ocurre en un flujo de cliente que paga), el código fuente completo del plugin y de todo lo enlazado se libere bajo AGPL, **o** se adquiera la licencia comercial de JUCE. El "uso personal" (compilar y ejecutar localmente sin distribución) sí está exento, pero el modo cliente rompe esa exención.

**Impacto:** Un plugin JUCE que procesa voces de clientes remunerados **no puede distribuirse legalmente sin pagar la licencia comercial de JUCE** o sin abrir todo el código bajo AGPL. Esto afecta también a `chowdsp_wdf` (GPL), que al enlazarse refuerza la obligación de open-source.

**Corrección propuesta (decisión de diseño obligatoria antes de escribir C++):**

```text
Opción A (recomendada para IAVQ / docencia): Mantener el plugin como proyecto AGPLv3 abierto.
   El motor Python (PyTorch/ONNX) corre como proceso separado → no se enlaza → no contamina.
   Publicar el plugin bajo AGPLv3 con LICENSE.md explícito.
Opción B (producción comercial cerrada): Presupuestar la licencia comercial de JUCE
   (coste por desarrollador) y sustituir chowdsp (GPL) por implementaciones WDF propias
   o por librerías BSD/MIT (p. ej. re-implementar el preamp con tanh + one-pole).