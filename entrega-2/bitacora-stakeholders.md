# Bitácora de interacciones con la organización

Actividad 12 de la entrega final (15 %). El enunciado pide una bitácora de al menos tres interacciones con los stakeholders durante el semestre, con los acuerdos sobre la problemática, el producto de datos, el enfoque analítico y los resultados, y la presentación final de los resultados y del producto, con la retroalimentación y los próximos pasos.

**Organización:** Multiaservi Consultores Ltda., que asesora a la alcaldía de un municipio colombiano.

**Reglas de este archivo.** El repositorio es público. Las personas se nombran por su cargo, no por su nombre, salvo que hayan aceptado aparecer. No se nombra el municipio ni se escriben cifras que lo identifiquen.

## Resumen

| # | Fecha | Medio | Participantes (cargos) | Temas | Acuerdo principal |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-10-17 | Videollamada, grabada en pantalla (23:41) | Representante de la consultora (especialista tributario); Daniel Felipe Triviño Santana y Joubert Daniel Álvarez | Problemática, objetivos y KPIs, producto de apoyo a la decisión, enfoque analítico, confidencialidad | La organización considera el proyecto útil y realista; el municipio no se nombra y los datos se trabajan con lo mínimo necesario |
| 2 | 2026-11-29 | Videollamada por Zoom (11:36) | Representante de la consultora (especialista tributario); Daniel Felipe Triviño Santana, Joubert Daniel Álvarez y Gabriel Bejarano | Demostración del producto desplegado: simulador de escenarios y perfil hipotético con el modelo de pago | Presentación final de resultados y del producto. Corregir cómo se muestran los rangos de avalúo; el despliegue es temporal |
| 3 | Pendiente | | | | |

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
  - Las normas no están armonizadas (la Ley 44 de 1990 es anterior a la Constitución y va por un lado, el catastro multipropósito por otro), y eso termina en protestas por aumentos desproporcionados; recomendó que el documento lo diga.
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

### 3. Pendiente

## Presentación final de resultados

Fue la interacción 2 (29 de noviembre de 2026, por Zoom): el equipo presentó el producto desplegado con los datos reales y el modelo elegido, y el representante de la consultora dio la retroalimentación y los próximos pasos que registra esa sección.
