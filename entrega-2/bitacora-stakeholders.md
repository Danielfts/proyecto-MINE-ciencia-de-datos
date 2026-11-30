# Bitácora de interacciones con la organización

Actividad 12 de la entrega final (15 %). El enunciado pide una bitácora de al menos tres interacciones con los stakeholders durante el semestre, con los acuerdos sobre la problemática, el producto de datos, el enfoque analítico y los resultados, y la presentación final de los resultados y del producto, con la retroalimentación y los próximos pasos.

**Organización:** Multiaservi Consultores Ltda., que asesora a la alcaldía de un municipio colombiano.

**Reglas de este archivo.** El repositorio es público. Las personas se nombran por su cargo, no por su nombre, salvo que hayan aceptado aparecer. No se nombra el municipio ni se escriben cifras que lo identifiquen.

## Resumen

| # | Fecha | Medio | Participantes (cargos) | Temas | Acuerdo principal |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-10-17 | Videollamada, grabada en pantalla (23:41) | Representante de la consultora (especialista tributario); Daniel Felipe Triviño Santana y Joubert Daniel Álvarez | Problemática, objetivos y KPIs, producto de apoyo a la decisión, enfoque analítico, confidencialidad | La organización considera el proyecto útil y realista; el municipio no se nombra y los datos se trabajan con lo mínimo necesario |
| 2 | 2026-11-29 | Videollamada por Zoom (11:36) | Representante de la consultora (especialista tributario); Daniel Felipe Triviño Santana, Joubert Daniel Álvarez y Gabriel Bejarano | Demostración del producto desplegado: simulador de escenarios y perfil hipotético con el modelo de pago | Presentación final de resultados y del producto. Corregir cómo se muestran los rangos de avalúo; el despliegue es temporal |
| 3 | 2026-08 a 2026-11 | Trabajo conjunto y correo, en los proyectos del predial de la consultora | Representante de la consultora (especialista tributario); Daniel Felipe Triviño Santana | Datos de catastro, facturación y cartera; reporte y mapa con simulación para el cliente; propuestas de tarifas para 2027 | Comparar propuestas contra el acuerdo vigente, con la progresividad como criterio; datos sin información personal |

## Interacciones

<!--
Plantilla: una sección por interacción, en orden de fecha.

### N. AAAA-MM-DD — Título corto

- **Medio:** reunión presencial / videollamada / correo / mensajería
- **Participantes:** cargos por la organización; integrantes del equipo
- **Propósito:**
- **Temas tratados:** problemática / producto de datos / enfoque analítico / resultados
- **Acuerdos:**
- **Cambios al proyecto que salieron de aquí:**
- **Próximos pasos:**
- **Evidencia:** acta, correo o grabación, y dónde está (fuera del repositorio si tiene datos personales)
-->

### 1. 2026-10-17 — Presentación de la propuesta del proyecto

- **Medio:** videollamada, grabada en pantalla (23:41).
- **Participantes:** por la organización, un representante de la consultora, especialista tributario. Por el equipo, Daniel Felipe Triviño Santana, que presentó, y Joubert Daniel Álvarez.
- **Propósito:** presentar la propuesta de la primera entrega (problemática, objetivos, KPIs y producto) y saber si a la organización le parece correcta y útil.
- **Temas tratados:**
  - *Problemática:* la actualización catastral del municipio, el alza de los avalúos y el ajuste de tarifas y beneficios para mitigarla; la política tributaria para 2027 debe acercar el impuesto a la realidad económica sin choques excesivos, sin perder progresividad y con el menor costo político. Cómo se decide hoy: la alcaldía radica un proyecto de acuerdo con la guía de la consultora y el Concejo lo debate y lo aprueba antes de fin de año.
  - *Producto de datos:* una herramienta de apoyo a la decisión para el consultor, que reemplace las hojas de cálculo (lentas y propensas a errores al simular escenarios en plena negociación), compare escenarios y lance alertas de progresividad y legalidad.
  - *Enfoque analítico:* el cálculo del impuesto es determinista; el modelo de *machine learning* entra para estimar si cada predio pagará, y así el recaudo esperado frente al potencial.
  - *Confidencialidad:* los datos son información privilegiada de la consultora.
- **Retroalimentación de la organización:**
  - El proyecto es importante y tiene un enfoque de realidad.
  - Pidió justificar en el documento la importancia de la actualización catastral para ordenar el territorio, con datos para tomar decisiones, y el papel de los municipios: más de 1 100, la gran mayoría de sexta categoría.
  - Citó el artículo 363 de la Constitución (equidad, eficiencia y progresividad del sistema tributario): históricamente las tarifas del predial se fijan sin datos, y el aporte del proyecto es distribuir la carga con base en ellos, con tarifas más bajas para la mayoría de los contribuyentes.
  - Como contexto, observó que la legislación nacional no tiene una regla única y coherente para gravar los predios y manejar el impacto de las actualizaciones catastrales: la Ley 44 de 1990 es anterior a la Constitución, y las leyes de tarifas, las normas del catastro multipropósito y las políticas del gobierno central van cada una por su lado. Eso termina en protestas por aumentos desproporcionados. Es una observación sobre el marco legal del país, que excede el alcance de este proyecto; no es una recomendación del proyecto.
  - Ofreció datos del caso de otro municipio que actualizó su catastro en 2017, para comparar el comportamiento del recaudo antes y después.
- **Acuerdos:** no nombrar el municipio y trabajar solo con los datos mínimos para el análisis; la organización propuso tramitar con su abogado un acuerdo de confidencialidad para el equipo y el profesor.
- **Cambios al proyecto que salieron de aquí:** el municipio no se nombra en ningún entregable; la progresividad y la legalidad quedaron como guardrails del producto, en línea con el artículo 363; en el reporte de la primera entrega, escrito al día siguiente, la sección 1 sustenta la relevancia con el avance de la actualización catastral en el país (dato del IGAC).
- **Próximos pasos:** los que se mencionaron (el acuerdo de confidencialidad, los aportes por escrito y el caso del otro municipio) no tuvieron seguimiento.
- **Evidencia:** grabación `mine_cda_interaccion_con_cliente_1_voz-ajustada.mp4` (con la voz del integrante subida de volumen) y su transcripción automática, en [evidencias/](evidencias/README.md); no se suben al repositorio.

### 2. 2026-11-29 — Presentación final del producto de datos

- **Medio:** videollamada por Zoom (11:36), con la aplicación desplegada en Cloud Run y compartida en pantalla.
- **Participantes:** por la organización, el mismo representante de la consultora. Por el equipo, Daniel Felipe Triviño Santana, que condujo la reunión, Joubert Daniel Álvarez, que hizo la demostración, y Gabriel Bejarano.
- **Propósito:** mostrar el prototipo funcional, en particular la parte con inteligencia artificial, y recoger la retroalimentación de la organización.
- **Temas tratados:**
  - *Producto de datos:* el simulador de escenarios 2027 (los cuatro escenarios de ejemplo, del que mantiene los límites de 2026 al que no respeta los topes legales, con las alertas que eso dispara) y el perfil de predio hipotético.
  - *Resultados:* el modelo de pago estima la probabilidad de que un predio pague; el historial de 2025 es lo que más pesa (un predio que pagó tiene una probabilidad alta y uno que no pagó, muy baja). Su utilidad para la organización: estimar, hasta cierta fecha, cuánto de lo liquidado se pagará, para planear el presupuesto municipal.
  - *Despliegue:* el despliegue es temporal, solo para la entrega, por practicidad y por confidencialidad.
- **Retroalimentación de la organización:**
  - En las tablas de rangos de avalúo, el "desde" de cada rango debe empezar una unidad por encima del "hasta" del anterior (si uno termina en 270, el siguiente empieza en 271), para que el límite no quede repetido en dos rangos; revisarlo en todas las tablas.
  - Lo que la ciencia de datos aporte al catastro y al predial está directamente relacionado con el desarrollo territorial de Colombia, que tiene atrasos enormes; es una necesidad apremiante en la que la universidad debe participar.
- **Acuerdos:** el despliegue se baja después de la entrega; el equipo toma los comentarios sobre los rangos.
- **Cambios al proyecto que salieron de aquí:** pendiente: mostrar los rangos como en un acuerdo de tarifas (el motor ya asigna cada avalúo a un solo rango, porque el límite superior no se incluye, pero la tabla muestra el mismo valor al final de un rango y al inicio del siguiente).
- **Próximos pasos:** ajustar la presentación de los rangos; con más datos y decisiones, mejorar el modelo para un uso real.
- **Evidencia:** grabación de Zoom, chat (el enlace a la aplicación) y transcripción automática, en [evidencias/](evidencias/README.md); no se suben al repositorio.

### 3. 2026-08 a 2026-11 — Trabajo con la consultora en sus proyectos del predial

- **Medio:** trabajo conjunto y correo, en los proyectos del impuesto predial que la consultora adelantó durante el semestre en varios municipios, entre ellos el del proyecto.
- **Participantes:** por la organización, el mismo representante de la consultora, que dirige esos proyectos. Por el equipo, Daniel Felipe Triviño Santana, que trabaja en ellos con la consultora.
- **Propósito:** no fueron reuniones del curso. Es el trabajo de la consultora del que salieron los datos, la problemática y la idea del producto, y en el que se hicieron versiones más completas de lo que el curso redujo a un prototipo.
- **Temas e hitos:**
  - *Datos y problemática (agosto a noviembre):* la consultora pide a las secretarías de Hacienda y de Planeación de sus clientes las bases de catastro, facturación y cartera del predial, y el representante las remite para el análisis: el 27 de agosto, la cartera del predial de un municipio, para la línea de apoyo al cobro persuasivo; el 14 y el 26 de noviembre, las bases de otros dos procesos.
  - *Producto (11 a 19 de noviembre):* para el municipio del proyecto se preparó el reporte del predial 2026 para el cliente y un mapa interactivo de los predios con una vista de simulación, en la que se edita una política tarifaria y se ve su efecto: la versión completa de lo que el curso convirtió en el motor de escenarios y la aplicación web.
  - *Enfoque analítico (15 a 28 de noviembre):* propuestas de tarifas para 2027 frente al acuerdo vigente, entre ellas una simplificada y una progresiva, con sus alivios; el 28 de noviembre se enviaron al representante las estructuras de los tres escenarios (el acuerdo vigente y las dos propuestas) para su revisión.
- **Acuerdos:** las propuestas se comparan contra el acuerdo vigente, con la progresividad como criterio; los datos se piden sin información personal de los propietarios, solo con el número predial para cruzar catastro y facturación (correo del 27 de noviembre); el análisis de la cartera apoya la estrategia de recaudo.
- **Cambios al proyecto que salieron de aquí:** los escenarios del producto (mantener lo vigente, una transición progresiva, llegar al tope legal y no aplicar topes) y el guardrail de progresividad siguen esa forma de comparar; la minimización de datos personales es la misma; el uso del modelo para priorizar el cobro (sección 10 del reporte) responde a la línea de cobro persuasivo de la consultora.
- **Próximos pasos:** validar las tarifas del motor del producto con las del acuerdo vigente, que la consultora ya tiene transcritas.
- **Evidencia:** los correos con el representante en la cuenta institucional de la consultora (27 de agosto; 14, 26, 27 y 28 de noviembre) y el historial del repositorio privado de esos proyectos (91 commits entre el 31 de octubre y el 27 de noviembre). No se suben porque identifican a los municipios.

## Presentación final de resultados

Fue la interacción 2 (29 de noviembre de 2026, por Zoom): el equipo presentó el producto desplegado con los datos reales y el modelo elegido, y el representante de la consultora dio la retroalimentación y los próximos pasos que registra esa sección.
