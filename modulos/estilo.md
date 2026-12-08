# ESTILO del cliente: imitar cómo canta, no solo cómo suena

Objetivo: tú cantas la guía (afinada y a tiempo); el resultado suena con el **timbre** del cliente y con su **manera de cantar**, pero sin sus errores.

## 1. Qué dice la investigación

- La investigación separa la voz en tres partes: **contenido** (qué se dice), **estilo** (acento, emoción, prosodia) y **timbre** (quién suena). Vevo (ICLR 2025, Meta y CUHK Shenzhen) imita timbre y estilo por separado desde unos segundos de referencia; su versión 1.5 incluye canto.
- En canto, "estilo" se define como **método de canto, emoción, ritmo, técnica y pronunciación** (TCSinger, 2024). El corpus abierto GTSinger anota seis técnicas: voz mixta, falsete, soplada, faríngea, **vibrato** y **glissando**.
- Los convertidores tipo RVC copian sobre todo el timbre y **siguen la curva de tono de la toma de entrada**. Esa es la llave para nuestra solución rápida.

## 2. La solución en dos capas

**Capa 1 (se construye ya, sin entrenar nada nuevo): trasplante de rasgos**
1. Del material del cliente se mide un **perfil de estilo**: frecuencia y profundidad del vibrato, cuándo aparece, cómo ataca las notas (desde abajo o desde arriba), cómo cae al final, cuánto tarda entre notas (glissando), su tendencia rítmica (adelantado o atrasado respecto del pulso), su rango dinámico y cuánto aire tiene la voz.
2. Tu toma se afina y se pone a tiempo con AFINAR y SINCRONIZAR.
3. Sobre tus notas afinadas se reconstruye la curva de tono **con los rasgos del cliente**: su vibrato, sus ataques, sus transiciones.
4. Esa curva entra al convertidor (RVC) entrenado con su voz: sale su timbre con su manera de cantar.
5. **Rasgos sí, errores no:** la afinación (el centro de cada nota) nunca entra en el perfil; viene de tu guía. Cada rasgo tiene su casilla y su **dosis** (0 a 100%).

Implementación de referencia: `estilo_cliente.py` (11 pruebas, incluida la tendencia rítmica: mide si el cliente canta adelantado o atrasado al pulso, ignorando las notas fuera de tiempo, que son error y no estilo): a partir de un cliente que canta con vibrato de 5.5 Hz, entradas desde abajo y 35 cents desafinado, el perfil recupera el vibrato y el ataque, descarta el desafine, y la curva final queda centrada en tus notas pero con su vibrato y su ataque.

**Capa 2 (investigación, después): estilo por IA**
Lo que la capa 1 no cubre (acento, pronunciación, color emocional, técnicas como voz soplada o faríngea) necesita modelos de imitación de estilo tipo Vevo o TCSinger. Se prueba con licencias que lo permitan (ver sección 4).

## 3. Lo que más pesa en el resultado (y no es software)

- **Tu guía:** el acento y la pronunciación vienen de tu toma. Cantar "a la manera del cliente" sigue siendo lo que más acerca el resultado.
- **La sesión del cliente:** además del material de timbre, pedirle que cante 2 o 3 temas a su manera (aunque desafine) da los datos de estilo.
- **Su tonalidad:** siempre en el registro cómodo del cliente.

## 4. Licencias: qué se puede usar con clientes que pagan

| componente | uso con clientes | nota |
| --- | --- | --- |
| RVC | sí | licencia MIT |
| Vevo 1.5 (pesos publicados) | **no** | licencia CC BY-NC-ND 4.0: no comercial y sin obras derivadas; sirve para estudiar el método |
| Seed-VC | revisar | repositorio archivado; verificar licencia de código y pesos |
| TCSinger, StyleSinger | revisar | código y modelos de investigación |
| GTSinger (datos) | revisar | útil para entrenar reconocimiento de técnicas si la licencia lo permite |
| Capa 1 (trasplante de rasgos) | sí | código propio |

Regla del proyecto: cada modelo o conjunto de datos entra con su licencia anotada; lo no comercial queda solo para pruebas internas.
