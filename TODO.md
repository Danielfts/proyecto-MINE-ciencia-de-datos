# TODO — Proyecto Final MINE-4101

Lista de pendientes derivada del enunciado ([Proyecto Final.pdf](Proyecto%20Final.pdf)).

| Entrega | Fecha límite | Reporte PDF | Video |
| --- | --- | --- | --- |
| Primera entrega | **Domingo 18 de octubre de 2026, 11:59 PM** | máx. 6 páginas | máx. 6 minutos |
| Entrega final | **Domingo 29 de noviembre de 2026, 11:59 PM** | máx. 12 páginas | máx. 12 minutos |

## Requisitos generales (aplican a ambas entregas)

- [x] Equipo de 4 integrantes (ver [README.md](README.md#integrantes))
- [x] Organización real y stakeholder de contacto definidos (alcance, expectativas y acceso a los datos)
- [x] Producto de datos con al menos 3 de estos componentes: modelo de ML, API REST (o equivalente), aplicación web/mobile, dashboard
- [x] Informar a los docentes si se usan técnicas o herramientas no cubiertas en clase
- [x] Repositorio de GitHub **público** y autocontenido, con todo indexado para fácil acceso
- [x] README con integrantes, alcance, conclusiones (insights), organización del repositorio, instrucciones de ejecución y dependencias
- [x] Archivo markdown adicional declarando el uso de IA: herramientas, prompts más relevantes o flujo de trabajo
- [x] Scripts/notebooks ejecutables sin errores, en un orden claramente especificado

## Primera entrega — 18 de octubre de 2026, 11:59 PM

Énfasis: entendimiento del negocio, enfoque analítico, recolección y entendimiento de los datos.

### 1. Definición de la problemática y entendimiento del negocio (10%)

- [x] Seleccionar la organización y la problemática u oportunidad a abordar
- [x] Documentar la información clave del negocio (estrategia, datos del sector) que sustenta su relevancia
- [x] Definir los objetivos del proyecto
- [x] Definir las métricas de negocio (KPIs) para la evaluación

### 2. Ideación (10%)

- [x] Identificar los potenciales usuarios, sus procesos actuales y sus dolores
- [x] Establecer los requerimientos del producto de datos
- [x] Definir los componentes analíticos y tecnológicos
- [x] Elaborar un mockup del producto

### 3. Aspectos éticos y legales (10%)

- [x] Identificar implicaciones éticas, de privacidad, confidencialidad, transparencia y regulatorias
- [x] Citar claramente las fuentes consultadas

### 4. Enfoque analítico (15%)

- [x] Definir las hipótesis o preguntas de negocio que guiarán la experimentación
- [x] Proponer las técnicas estadísticas, de visualización y/o de ML para responderlas
- [x] Plantear las métricas de evaluación de la calidad del modelo

### 5. Recolección de datos (10%)

- [x] Describir las fuentes de datos según su estructura e importancia
- [x] Elaborar el diccionario de datos, al menos de las entidades o atributos más relevantes (ver [datos/base-podada/diccionario-de-datos.md](datos/base-podada/diccionario-de-datos.md))

### 6. Entendimiento de los datos (35%)

- [x] Reporte de análisis exploratorio
- [x] Reporte de calidad de los datos
- [x] Evidenciar técnicas univariadas y multivariadas, gráficas y no gráficas
- [x] Validar la calidad y suficiencia de los datos para la solución planteada

### 7. Conclusiones iniciales (10%)

- [x] Primer conjunto de conclusiones e insights
- [x] Acciones próximas a ejecutar

### Formato de entrega

- [x] Reporte PDF ejecutivo: una columna, Arial 12, máx. 6 páginas, sin portada ni tabla de contenidos, con enlaces al repositorio
- [x] Video de sustentación ejecutiva en YouTube, máx. 6 minutos, con participación similar de todos los integrantes
- [x] Diapositivas incluidas en el repositorio
- [x] README y declaración de uso de IA actualizados

## Entrega final — 29 de noviembre de 2026, 11:59 PM

Énfasis: modelado, evaluación y despliegue del producto de datos.

### 8. Preparación de datos (20%)

- [x] Describir el proceso y mostrar evidencia de los datos preparados
- [x] Detallar las transformaciones: nuevas características, codificación de categóricas, normalización, estandarización, imputación de faltantes, etc.
- [x] Diagrama de bloques funcional de los procesos implementados (recomendado)

### 9. Estrategia de validación y selección de modelo (5%)

- [x] Definir la estrategia de experimentación para entrenar y seleccionar el mejor modelo
- [x] Separar los datos en entrenamiento, validación y prueba
- [x] Reporte breve verificando que los subconjuntos conservan la distribución del conjunto original

### 10. Construcción y evaluación del modelo (20%)

- [x] Entrenar modelos con al menos 3 algoritmos y distintos conjuntos de hiperparámetros (ver [notebook 10](entrega-2/notebooks/10-construccion-y-evaluacion-del-modelo.ipynb))
- [x] Evaluación cuantitativa con las métricas definidas en el enfoque analítico
- [x] Evaluación cualitativa complementaria (en la medida de lo posible)
- [x] Establecer oportunidades de mejora de los modelos

### 11. Construcción del producto de datos (20%)

- [x] Prototipo funcional con el mejor modelo, API REST (o equivalente), aplicación web/mobile y/o dashboard
- [x] Mecanismo de despliegue
- [x] Diagrama de arquitectura del producto de datos

### 12. Retroalimentación por parte de la organización (15%)

- [x] Bitácora con al menos 3 interacciones con los stakeholders durante el semestre
- [x] Registrar los acuerdos sobre problemática, producto de datos, enfoque analítico y resultados
- [x] Presentar los resultados y el producto a los stakeholders, y recoger retroalimentación y próximos pasos

### 13. Conclusiones (15%)

- [x] Resumen ejecutivo con los resultados más relevantes
- [x] ¿Se cumplieron los objetivos del proyecto?
- [x] ¿Cuáles fueron las mayores dificultades durante el desarrollo?
- [x] ¿Cómo se impactarían los KPIs una vez el producto sea usado por usuarios reales?
- [x] ¿Qué condiciones deberían tener los datos para obtener mejores resultados?
- [x] ¿El mejor modelo es suficiente para resolver el problema u oportunidad?

### 14. Autoevaluación y evaluación grupal (10%)

- [ ] Cada integrante completa la autoevaluación y la evaluación de sus compañeros (formulario enviado el 30 de noviembre, día posterior a la entrega)

### Formato de entrega

- [x] Reporte PDF incremental: incluye los resultados de la primera entrega ajustados según las recomendaciones recibidas (ver [entrega-1/retroalimentacion.md](entrega-1/retroalimentacion.md))
- [x] Reporte PDF ejecutivo: una columna, Arial 12, máx. 12 páginas, sin portada ni tabla de contenidos, con enlaces al repositorio
- [x] Video de sustentación ejecutiva en YouTube, máx. 12 minutos, con participación similar de todos los integrantes
- [x] Diapositivas incluidas en el repositorio
- [x] README y declaración de uso de IA actualizados
