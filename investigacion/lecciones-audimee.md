# Lecciones de Audimee para el motor y el plugin

Fuente: audimee.com (conversión de voz cantada, clonación, armonías, separación y "texto a voz cantada"). Se toman ideas de funcionamiento, no código, voces ni diseño.

## Lo que confirma nuestro plan

- Flujo "afinar antes de convertir": Audimee ofrece un editor de tono para ajustar la melodía **antes** de convertirla a otra voz. Es nuestra regla: AFINAR y SINCRONIZAR antes de CLONAR.
- Entrenar una voz con 10 a 15 minutos de grabaciones limpias: coincide con nuestro protocolo.
- Una guía de conversión con consejos para mejores resultados: equivale a nuestro protocolo de grabación del cliente.

## Lo que agregamos

| idea | dónde entra | prioridad |
| --- | --- | --- |
| **Voz cantada desde letra y melodía**: dibujar o importar una melodía MIDI, escribir la letra sobre las notas y oírla cantada; volver a cantar una sola palabra; hasta seis cantantes apilados; exportar WAV, MP3 o MIDI | Módulo nuevo (fase de investigación): demos y guías para clientes, coros sin grabar | media, después de la cola actual |
| Armonías: hasta cinco pistas desde una toma, de **dobles al unísono** a líneas propias | COROS (agregar "dobles al unísono" como tipo de voz) | alta |
| Mezclar **hasta 4 voces** en una nueva | CLONAR (antes: 2 voces) | baja |
| Separar la voz principal de los **coros de fondo**, y quitar reverb, eco y ruido | LIMPIAR profundo | media |

## Cómo haríamos "voz desde letra" con piezas abiertas

1. Síntesis de canto desde MIDI y letra con un sintetizador abierto (por ejemplo DiffSinger, que se usa con OpenUtau). **Cada banco de voz tiene su propia licencia, muchas no comerciales**, y casi no hay bancos en español: hay que verificar o crear uno propio.
2. Convertir esa voz sintética al timbre deseado con RVC (tu voz o una voz con permiso). Así la síntesis solo pone la melodía y la letra, y el timbre lo da un modelo propio.
3. Para clientes: sirve para demos y guías; el resultado final sigue las reglas de permiso, licencia y marca de agua.

## Oportunidad para Alex

- Las voces de Audimee están entrenadas sobre todo con canto en inglés y advierten que los idiomas muy distintos rinden peor. Un banco de voces **en español latino**, propio y con permiso, es una ventaja real para su mercado.
- Su biblioteca es de voces con derechos comerciales despejados. El equivalente propio sería un banco de cantantes que firman un contrato de uso de voz con pago o regalías; nunca voces sin contrato.
