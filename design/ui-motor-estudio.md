# Interfaz del motor de estudio (reemplaza los formularios actuales)

Maqueta interactiva: https://claude.ai/artifact/9KDhzcAQMV2bnQsMD6FedC#artboard-Motor
Estilo: estación de trabajo vocal oscura, inspirada en la forma de trabajar de Revoice Pro (línea de tiempo con guía y tomas, lista de procesos) y Nectar (perillas grandes y panel de proceso). Se toma la forma de trabajo, **no** el aspecto exacto, los nombres ni los iconos de esos programas.

## Estructura (ventana de 1440 × 900, mínima 1200 × 760)

1. **Barra superior:** nombre del cliente y canción; transporte (inicio, reproducir/pausar, repetir sección); tiempo en `mm:ss.mmm`; tempo y tonalidad; estado del permiso y del motor; A/B; botón Exportar WAV.
2. **Cabeceras de pista (izquierda, 210 px):** Guía (azul), Toma del cliente (ámbar), Resultado (verde); silencio, solo y medidor por pista.
3. **Línea de tiempo (centro):** regla de tiempo; **carril de frases** con la ruta de cada frase (A o B); forma de onda de cada pista; curva de tono encima de guía y toma; cursor de reproducción; puntos de sincronía (línea punteada) y zonas protegidas (sombra amarilla). Zoom con la rueda y Ctrl, desplazamiento con arrastre.
4. **Inspector (derecha, 330 px):** pestañas Ruta A · Match y Ruta B · Clonar para la frase seleccionada; tres grupos de perillas:
   - Ruta A: Tiempo (tightness, tolerancia, desplazamiento máximo), Tono (afinación, ajuste fino, formante, modo SmartPitch), Nivel (fuerza, ataque, caída).
   - Ruta B: Voz (parecido, transposición, protección de consonantes), Estilo del cliente (vibrato, ataques, ritmo), Salida (mezcla, formante, nivel; marca de agua fija en sí).
   - Botones Vista previa y Procesar frase.
5. **Panel inferior con pestañas (220 px):**
   - **Procesos:** lista numerada (proceso, entrada → guía, estado con color, acción).
   - **Cliente y permiso:** tarjetas de cliente, permiso (verificado o no), retención y canciones autorizadas. El registro y la verificación se hacen en un **asistente paso a paso** (ventana modal), no en un formulario fijo.
   - **Voces:** tarjetas con estado y progreso de entrenamiento; "+ Nueva voz" abre el asistente de material.
   - **Exportar:** formato, inicio alineado, pistas, marca de agua.

## Comportamientos

- Arrastrar WAV a una pista la carga (guía o toma).
- Las frases se detectan solas por silencios (`clonar_dataset.cortar_por_silencios`) y se pueden partir o unir a mano.
- Un clic en una frase la selecciona; otro clic cambia su ruta entre A y B. El inspector muestra los ajustes de esa frase.
- Perillas: arrastre vertical, Mayús para ajuste fino, doble clic vuelve al valor por defecto, rueda del ratón, escribir el valor.
- Reproducción con Web Audio; A/B cambia entre resultado y toma original sin cortar.
- Los procesos corren en el motor y muestran progreso por WebSocket.
- Atajos: espacio reproduce, A/B cambia de versión, flechas recorren frases.

## Técnica sugerida

- Mantener el motor FastAPI; la interfaz como una sola página servida por él.
- Formas de onda y curvas de tono dibujadas en `<canvas>` con picos precalculados por el motor (por ejemplo 200 por segundo); si se usa una librería, verificar su licencia (no AGPL).
- Colores y tipografía de `design/tokens.json`.
- Sin `localStorage` para datos de clientes: todo vive en el motor (base cifrada).
