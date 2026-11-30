# Declaración de uso de IA — entrega final (entrega 2)

Partes del proyecto en las que se utilizó inteligencia artificial durante la entrega final (25 a 30 de noviembre de 2026), según lo exige el enunciado. Lo de la primera entrega está en [su declaración](../entrega-1/USO_DE_IA.md). Resume la bitácora detallada que lleva el equipo.

## Herramientas

- **Claude Code** (CLI y extensión de VS Code), con el modelo Claude Opus 5.5 de Anthropic: trabajo dentro del repositorio (notebooks, código del producto y del video, LaTeX, commits e issues de GitHub). Nicolás y Gabriel también lo usaron en sus propias sesiones (notebooks 08 a 10; despliegue y sección 11).
- **Subagentes de Claude Code con Claude in Chrome**: recorrieron la aplicación desplegada y descargaron de WhatsApp Web las grabaciones de voz de los integrantes.
- **Conector de Gmail de Claude**: búsqueda, en la cuenta institucional de la consultora, de los correos con el representante de la organización que documentan la tercera interacción.
- **Whisper en local** (large-v3 con OpenVINO en la GPU del equipo, y faster-whisper): transcripción de las dos reuniones con la organización y de las grabaciones de voz del video, sin enviar el audio a ningún servicio.
- **Gemini TTS por Vertex AI** (Google): voz de prototipo del video, para medir los tiempos. La voz final es la de cada integrante.

## Partes del proyecto en las que se utilizó IA

Los números remiten a la lista de pasos de la sección siguiente.

### Implementación

Andamiaje de la entrega (paso 1); preparación de los datos, estrategia de validación y modelos (pasos 2 y 3); revisión e integración del producto y del despliegue (paso 4); grabación de la demostración de la aplicación y herramientas para montar el video con la voz grabada (pasos 8 y 10).

### Interpretación de resultados

Lectura de los resultados de los modelos y la recomendación de cuál usar para qué (paso 3); revisión de cifras del reporte frente a los notebooks (pasos 5 y 7).

### Documentación

Secciones 8 a 13 del reporte y ajuste de las secciones heredadas a su espacio (pasos 5 y 7); bitácora de interacciones con la organización (paso 9); guion del video (paso 6); corrección de una mala lectura de la IA que encontró un integrante (paso 11).

## Pasos más relevantes, en orden cronológico

1. **Andamiaje de la entrega final** (25 nov., implementación). La IA creó `entrega-2/` siguiendo las convenciones de la primera entrega, con un espacio fijo por sección en el reporte, proporcional a su peso en la nota, que avisa al compilar si una sección se pasa; reunió el material del curso y tomó el sitio de prácticas como referencia para la preparación, la validación, los modelos y el despliegue.
2. **Preparación de datos y validación** (25 y 26 nov., implementación; sesión de Nicolás). Notebooks 08 y 09: unidad de análisis, valores de relleno a faltantes con indicadores, características conocidas antes del pago y partición 70/15/15 estratificada, con la verificación de que conserva la distribución. A pedido de Nicolás, la IA revisó si los predios de un mismo dueño quedaban repartidos entre entrenamiento y validación; como sí pasaba, cambió la partición para agrupar por dueño.
3. **Modelos** (25 a 28 nov., implementación e interpretación). Línea base, regresión logística y árbol de decisión (sesión de Nicolás), y *gradient boosting* con 48 conjuntos de hiperparámetros, la elección con una regla fijada antes de ver los resultados y la evaluación única en prueba (notebook 10). Las dos decisiones de diseño (sin detención temprana y sin pesos balanceados) las aprobó el equipo.
4. **Producto y despliegue** (27 y 28 nov., implementación). La IA propuso el contrato entre los datos y la aplicación para que Joubert construyera la aplicación sin los datos reales, revisó su rama (comparó su preparación y su partición con las de los notebooks y probó todas las rutas de la API) y la del despliegue de Gabriel antes de fusionarlas, y dejó los hallazgos en un issue.
5. **Reporte** (28 y 29 nov., documentación). Redactó las secciones 8 a 10 a partir de los notebooks; recortó las secciones heredadas de la primera entrega para que quepan en su espacio, sin quitar lo que pide la rúbrica; integró la sección 11 a partir del texto de Joubert y del de Gabriel; reescribió la sección 7 (5/10 en la primera entrega) y redactó la 13. Cada versión se compiló para comprobar que el reporte queda en 12 páginas con Arial.
6. **Guion del video** (28 y 29 nov., documentación). Narración de las secciones 1 a 13 repartida entre los cuatro integrantes, con la voz de prototipo para medir los tiempos frente al límite de 12 minutos, y una copia del guion para grabar.
7. **Revisión del trabajo del equipo** (29 nov., interpretación). Compiló el reporte que Nicolás no pudo compilar, verificó sus cifras contra el notebook 10 y encontró que las secciones heredadas se pasaban de su espacio.
8. **Demostración de la aplicación** (29 nov., implementación). Un subagente recorrió la aplicación desplegada; la IA escribió un grabador que maneja Chrome sin interfaz y graba 60 s de uso sin voz, cuadro a cuadro, adaptado del que el equipo usó en otro curso. En la revisión encontró un error en el campo de avalúo del perfil hipotético, que quedó documentado.
9. **Bitácora de interacciones** (29 nov., documentación). Transcribió en local las dos reuniones grabadas con la organización, cruzó la segunda con cuadros del video y redactó la bitácora y la sección 12 por categoría (problemática, producto, enfoque analítico y resultados). Para la tercera interacción, buscó en el correo de la consultora y en el historial de sus proyectos del predial la evidencia del trabajo con la organización durante el semestre. La organización aparece por el cargo de su representante y el municipio no se nombra.
10. **Montaje del video** (29 nov., implementación). Herramientas para cortar las grabaciones de cada integrante en un clip por paso del guion (transcripción local con marcas de tiempo por palabra y alineación con el texto) y para montar el video con la voz grabada y la demostración dentro de su marco. Los pasos sin grabación usan la voz de prototipo, para montar por partes.
11. **Corrección de una mala lectura de la IA** (30 nov., documentación; revisión de un integrante). Al leer el reporte ya entregado, Daniel encontró que la recomendación final le atribuía a la organización una petición que no hizo. En la primera reunión, su representante observó, como contexto, que la ley nacional no tiene una regla única y coherente para gravar los predios y manejar el impacto de las actualizaciones catastrales; la IA lo había resumido como "armonizar las normas del predial con las del catastro multipropósito" y lo había puesto como recomendación del proyecto. Con la explicación de Daniel, la IA lo quitó de la recomendación de la sección 13 y lo dejó como una observación de contexto, que excede el proyecto, en la sección 12 y en la bitácora. El cambio se subió después de la hora de cierre. El video publicado conserva la frase anterior en la sección 12.

## Prompts más relevantes

Copiados textualmente, en el idioma en que se escribieron. Lo que va entre corchetes reemplaza datos personales u omite parte del texto.

- Andamiaje (paso 1):
  > please scaffold a directory for entrega 2, with subdirectories, notebooks, and templates for all the deliveries we need and following the conventions of entrega-1
- Partición por dueño (paso 2, sesión de Nicolás):
  > Algo que no verificamos es que los datos esten correctamente partidos entre dueños del mismo predio y que no sse repartan entre train y val, revisemos eso, en caso de que exista esa fuga realicemos la particion agrupando por dueño, de modo que la particion no separe esos grupos y siga estratificada
- Modelos (paso 3, sesión de Nicolás):
  > En entrega-2/notebooks/10-construccion-y-evaluacion-del-modelo.ipynb construye la línea base, la regresión logística y el árbol de decisión, y deja el gradient boosting para otro integrante. [...]
- Producto (paso 4):
  > is it possible we can create a schema for joubert to create the app, such that it is then very easy to plug in the data?
- Reporte (paso 5):
  > draft 8 - 10 in the report. then assign an issue for joubert to write about the product and gabriel to write about the deployment. [...]
- Guion (paso 6):
  > we should shorten sections 1-7. Use the gemini voice to reach an adequate total 11.30 - 12 minute total runtime. for sections we still cannot write down, create placeholders that simulate what the actual section would read when properly written
- Demostración (paso 8):
  > explore the deployed demo app in chrome, get a hang of its key features (remember, its more important to show and impress while minimizing criticism surface). Then record the clip. No narration, just usage demo. [...]
- Transcripción (paso 9):
  > Yeah, let's try transcribing both meetings locally. In a very efficient way. [...] We will only consider vertex if the quality is very, very bad. [...]
- Montaje (paso 10):
  > send an opus subagent to open whatsapp web [...] and download the audios sent by joubert and gabriel, and begin assembling the video with that (in a way that we can continue building it progressively)
- Corrección de una mala lectura (paso 11):
  > [...] In the final recommendations this is a misinterpretation of what [el representante de la organización] said: como pidió la organización, armonizar las normas del predial con las del catastro multipropósito

  > What he meant when saying that predial and cadastre are not in harmony was that national law does not have a single, consistent and coherent ruling on taxing properties and handling the impacts of cadastral updates. it was a context observation, and its beyond our problem

## Flujo de trabajo apoyado por IA

- **El equipo decide, la IA ejecuta y verifica.** Las decisiones de fondo (unidad de análisis, partición por dueño, elección del modelo, qué va en cada sección y quién lee cada parte del video) las tomó el equipo; la IA propuso opciones, las implementó y dejó en la bitácora qué verificó y qué no.
- **Verificación antes de afirmar.** Los notebooks se ejecutaron de principio a fin; el reporte se compiló en cada cambio para comprobar el espacio de cada sección, las 12 páginas y la fuente; las cifras del reporte y del video se cotejaron con los notebooks; las transcripciones y los cortes de voz se revisaron con su porcentaje de texto reconocido.
- **Datos protegidos.** Las grabaciones de las reuniones, sus transcripciones, los audios del video y el archivo de datos no se suben al repositorio; la transcripción se hizo en local, y ninguna salida muestra datos por predio ni nombra al municipio.
- **Errores de la IA, a la vista.** Por ejemplo, la IA leyó mal los avisos de espacio del registro de LaTeX e informó que unas secciones se pasaban por una o dos líneas cuando eran más de veinte; lo detectó al revisar el PDF y se corrigió antes de recortar. Otro no lo detectó la IA: la mala lectura de lo que dijo la organización sobre el marco legal, que encontró un integrante al leer el reporte (paso 11).
