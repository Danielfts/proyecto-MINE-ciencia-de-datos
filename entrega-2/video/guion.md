# Guion: Entrega final

Generado a partir de `video_entrega_2.py`. No lo edite a mano: cambie la narración en ese archivo y vuelva a generarlo desde la raíz del repositorio con

    uv run python -m herramientas_video.guion entrega-2/video/video_entrega_2.py

**Duración: 11:54** de un máximo de 12:00.
Tiempos estimados a 15 caracteres por segundo; cambian cuando cada quien lea su parte.

| Integrante | Tiempo de voz | Participación | Palabras |
| --- | --- | --- | --- |
| Daniel Felipe Triviño Santana | 3:21 | 31% | 464 |
| Nicolas Bedoya Figueroa | 2:50 | 26% | 403 |
| Joubert Daniel Álvarez | 2:43 | 25% | 383 |
| Gabriel Bejarano | 2:01 | 19% | 301 |

> **Bloque de Daniel Felipe Triviño Santana: 1:02 de voz** (0:01 a 1:07)

## Portada

**0:01 · Daniel Felipe Triviño Santana**

Transición predial 2027: un producto de datos para fijar las tarifas del impuesto predial después de una actualización catastral. Esta es nuestra entrega final.

## 1. Problemática y entendimiento del negocio

**0:16 · Daniel Felipe Triviño Santana**

Multiaservi Consultores asesora a un municipio colombiano que acaba de actualizar su catastro: el avalúo mediano se multiplicó por 4,1. Aun así, en 2026 se facturó solo la mitad del impuesto pleno, y los límites al aumento vencen en 2027. El objetivo es comparar escenarios de tarifas que acerquen el impuesto al pleno sin un choque excesivo para los predios de mayor impuesto.

## 2. Ideación: el producto de datos

**0:48 · Daniel Felipe Triviño Santana**

Lo usan los consultores, que hoy arman cada propuesta en hojas de cálculo. Proponemos cuatro piezas: un motor de escenarios, un modelo de probabilidad de pago, una API y una aplicación web. Al Concejo llega un escenario congelado, con sus cifras explicadas en palabras simples.

> **Bloque de Joubert Daniel Álvarez: 1:47 de voz** (1:08 a 3:03)

## 3. Aspectos éticos y legales

**1:08 · Joubert Daniel Álvarez**

Los datos catastrales vinculan predios con personas. Por eso el archivo de análisis no tiene nombres ni documentos, ninguna salida muestra un predio individual, y el motor respeta los topes legales al aumento del impuesto.

## 4. Enfoque analítico

**1:25 · Joubert Daniel Álvarez**

Dos preguntas guían el trabajo. La primera, qué tarifas y límites acercan el impuesto al pleno sin un choque excesivo, la responde el motor de escenarios. La segunda, qué tan bien se anticipa si un predio pagará, es una clasificación binaria con tres algoritmos, evaluada con ROC-AUC, pérdida logarítmica y calibración, frente a la tasa de pago de cada grupo del historial.

## 5. Recolección de datos

**1:52 · Joubert Daniel Álvarez**

Los datos vienen del levantamiento catastral, en el modelo LADM-COL, y de la facturación del predial de 2025 y 2026. Se unen por número predial en un archivo de 22 220 predios, sin datos personales.

## 6. Entendimiento de los datos

**2:14 · Joubert Daniel Álvarez**

Al entender los datos encontramos un avalúo muy asimétrico, que depende sobre todo del tamaño, y un impuesto muy concentrado: el 1 % de los predios con mayor impuesto factura casi la mitad del total. Y el historial de 2025 domina el pago: pagó el 80 % de quienes pagaron y casi nadie de quienes no. La incertidumbre está en los predios sin registro. La bitácora de calidad registra 32 problemas, sobre todo valores de relleno, que pasan a faltantes con un indicador.

## 7. Conclusiones iniciales

**2:51 · Joubert Daniel Álvarez**

En síntesis, los datos alcanzan para las dos preguntas: la facturación cubre el 87 % del levantamiento, y el historial de pago es una base sólida para el recaudo esperado.

> **Bloque de Nicolas Bedoya Figueroa: 2:50 de voz** (3:05 a 5:57)

## 8. Preparación de datos

**3:05 · Nicolas Bedoya Figueroa**

Para preparar los datos partimos de los 22 220 predios del levantamiento. El modelo usa los 18 802 predios privados que Hacienda facturó en 2026: sin vías, bienes de uso público ni predios públicos, que suelen estar exentos. Lo que predecimos es si cada predio ya había pagado su impuesto de 2026 al corte de septiembre. El 65 % lo había hecho.

Separamos dos tipos de transformación. Las reglas fijas, como pasar a faltante los valores de relleno o crear características nuevas, no aprenden nada de los datos y se aplican antes de partirlos. Lo que sí aprende de los datos, como las medianas para imputar, las categorías del one-hot o la estandarización, se ajusta solo con entrenamiento, para no filtrar información de validación ni de prueba.

Construimos 25 características conocidas antes del pago. La más fuerte es el historial de 2025, con una categoría propia para los predios sin registro. Las demás describen el valor y el tamaño del predio, en escala logarítmica; el edificio, con los pisos y el terreno de la matriz en la propiedad horizontal; y al dueño: cuántos predios tiene y cómo pagaron sus otros predios el año anterior.

Y un hallazgo que cambió el modelo: el impuesto facturado parecía la mejor variable, pero en unas pocas tarifas exactas pagaban casi todos o casi nadie. Todo indica que el valor registrado cambia cuando el predio paga. Usarlo sería predecir con información posterior al pago, así que quedó fuera del modelo. Solo lo conservamos para calcular el recaudo esperado.

## 9. Estrategia de validación

**5:00 · Nicolas Bedoya Figueroa**

Para validar, partimos los predios en 70 % para entrenar, 15 % para validar y 15 % para la prueba final. Pero no al azar: hay dueños con cientos de predios que pagan todos o no paga ninguno. Si un mismo dueño queda a los dos lados, el modelo acierta por reconocerlo, no por haber aprendido. Por eso cada dueño grande va entero a un solo subconjunto.

Esa decisión cambia la evaluación. Con una partición al azar, la regresión logística y el árbol parecían mejores que la línea base; con la partición por dueño, su pérdida logarítmica queda igual a la de la línea base. Los tres subconjuntos conservan la tasa de pago y la composición del conjunto original. Con validación elegimos los modelos, y la prueba se usa una sola vez, al final: así, su cifra es una estimación honesta de lo que el modelo hará con datos nuevos.

> **Bloque de Gabriel Bejarano: 1:40 de voz** (5:59 a 7:39)

## 10. Construcción y evaluación del modelo

**5:59 · Gabriel Bejarano**

Probamos tres algoritmos con distintos hiperparámetros: regresión logística, un árbol de decisión y gradient boosting, cien conjuntos en total. Los comparamos con la línea base, la tasa de pago de cada grupo del historial, y elegimos por la pérdida logarítmica en validación, con una regla fijada antes de ver los resultados.

El gradient boosting fue el único que superó a la línea base en validación. En prueba, que usamos una sola vez, ordena mejor el riesgo de no pago: un ROC-AUC de 0,80 frente a 0,76, y encuentra al 54 % de los predios que no pagan, frente al 39 % de la línea base.

Pero sus probabilidades no son mejores: su pérdida logarítmica queda igual a la de la línea base, y su recaudo esperado se queda 3,9 % por debajo de lo pagado, frente a 0,9 % de la línea base. Por eso proponemos usarlo para priorizar el cobro, y la tasa por grupo para el recaudo de los escenarios.

¿Y un modelo más complejo? Con árboles más grandes, el gradient boosting mejoraba apenas una centésima en validación, a cambio de más sobreajuste, y la partición por dueño ya nos había mostrado cuánto se infla una evaluación optimista. Por eso nos quedamos con el conjunto elegido.

El modelo aprende sobre todo del historial y del dueño: cuántos predios tiene y cómo pagaron los demás. Mejoraría con fechas de pago y cartera, con un identificador anonimizado del dueño y eligiendo los hiperparámetros con validación cruzada por dueño.

> **Bloque de Joubert Daniel Álvarez: 0:56 de voz** (7:41 a 9:06)

## 11. Producto de datos

**7:41 · Joubert Daniel Álvarez**

El producto junta cuatro piezas: el motor de escenarios y el modelo de pago, servidos por una API en FastAPI, y una aplicación web en Dash. Todo lo que muestra es agregado: ningún predio individual.

> **Grabación de la aplicación: 60 s** (7:56 a 8:56). Recorrido por un escenario en el navegador: tarifas, alertas, indicadores, recaudo esperado y exportación. Al montar el video, la grabación reemplaza el marco amarillo y este texto se dice sobre ella.

En la aplicación, el consultor parte de un escenario y ajusta las tarifas por destino y avalúo, y los límites de crecimiento. Al instante ve las alertas de legalidad, progresividad y vivienda de menor avalúo, los dos indicadores, el recaudo esperado y una lectura en palabras simples. Puede comparar escenarios y exportar el elegido, congelado y con su código de versión, para el Concejo. También puede probar un predio hipotético para explicar cómo cambiaría su impuesto.

Y el modelo se puede cambiar sin tocar el código: basta reemplazar su archivo y recargarlo desde la aplicación, que muestra cuál está activo y sus métricas.

> **Bloque de Gabriel Bejarano: 0:22 de voz** (9:07 a 9:29)

**9:07 · Gabriel Bejarano**

Para desplegarlo usamos Docker: una imagen sin datos, que los lee en solo lectura, y otra con datos sintéticos para probarlo en cualquier equipo. Lo desplegamos en Google Cloud Run como prueba de concepto, con la API oculta detrás de la aplicación. Cualquier evaluador puede levantarlo con un solo comando de Docker Compose.

> **Bloque de Daniel Felipe Triviño Santana: 2:19 de voz** (9:31 a 11:54)

## 12. Retroalimentación de la organización

**9:31 · Daniel Felipe Triviño Santana**

*[Texto simulado, pendiente de escribir]* Durante el semestre tuvimos tres reuniones con Multiaservi. En la primera, el 17 de octubre, acordamos el alcance: escenarios de tarifas para 2027 y el recaudo esperado, siempre con cifras agregadas. En la segunda revisamos los avances del modelo y del producto, y la consultora pidió validar el motor con el acuerdo de tarifas vigente y aclarar qué valor registra la facturación.

*[Texto simulado, pendiente de escribir]* Esas conversaciones cambiaron el proyecto: le dimos prioridad a las alertas de legalidad y de vivienda de menor avalúo, que son las que más pesan en el Concejo, y a la exportación de un escenario congelado para sustentar la decisión.

*[Texto simulado, pendiente de escribir]* En la presentación final, la consultora valoró poder comparar escenarios en minutos y explicar cada tarifa en palabras simples. Como próximos pasos acordamos validar el motor con el impuesto de 2026 y probar el producto con datos de pago actualizados antes de llevar una propuesta al Concejo. Cada reunión quedó registrada en la bitácora de interacciones.

## 13. Conclusiones

**10:43 · Daniel Felipe Triviño Santana**

En conclusión, el producto cumple su objetivo: compara escenarios con los dos indicadores y las alertas, y estima el recaudo esperado. El modelo ordena bien el riesgo de no pago, aunque para el recaudo basta la tasa de pago por historial.

Las mayores dificultades fueron la fuga de información en el impuesto facturado y los dueños con cientos de predios, que nos obligaron a partir los datos por dueño. Con fechas de pago, cartera y un identificador del dueño, el modelo mejoraría.

¿Basta el mejor modelo? Para priorizar el cobro aporta: encuentra más predios que no pagarán que la línea base. Para el recaudo de los escenarios no hace falta, porque la tasa por historial es más precisa. Lo que más falta no es un algoritmo mejor, sino mejores datos.

*[Texto simulado, pendiente de escribir]* Con el producto en uso, la consultora podría acercar el impuesto facturado al pleno en cada vigencia, eligiendo un escenario que mantenga el aumento en la cola por debajo del umbral que fije la administración, y sustentarlo ante el Concejo con cifras verificables. Gracias.
