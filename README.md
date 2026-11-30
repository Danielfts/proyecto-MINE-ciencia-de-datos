# Proyecto Final — MINE-4101 Ciencia de Datos Aplicada

Proyecto final del curso MINE-4101: Ciencia de Datos Aplicada (semestre 2026-20), Universidad de los Andes.

## Integrantes

Estos son los nombres que deben aparecer en todas las entregas y artefactos del proyecto (reportes, diapositivas, videos y documentación):

- Daniel Felipe Triviño Santana
- Nicolas Bedoya Figueroa
- Joubert Daniel Álvarez
- Gabriel Bejarano (desde la entrega final; no participó en la primera)

## Alcance

**Organización.** Multiaservi Consultores Ltda., firma de contabilidad pública y gestión tributaria territorial, asesora a la alcaldía de un municipio colombiano que acaba de terminar una actualización catastral. Los avalúos subieron de forma abrupta (en la mediana, cerca de cuatro veces entre 2025 y 2026), y aun con tarifas más bajas y límites transitorios al crecimiento del impuesto predial, en 2026 se facturó apenas la mitad del impuesto que corresponde a los nuevos avalúos.

**Problema.** Para la vigencia 2027, última en la que rigen esos límites, la alcaldía debe radicar ante el Concejo una política de tarifas y límites que acerque el impuesto a los nuevos avalúos sin choques excesivos, sin perder progresividad ni recaudo y con el menor costo político posible.

**Producto de datos.** Una herramienta de apoyo a la decisión para la consultora, que permite comparar escenarios de tarifas y límites. La decisión la toman personas; el producto no la automatiza. Componentes:

- un motor de escenarios determinista, que aplica tarifas y límites a cada predio;
- un modelo de *machine learning* que estima la probabilidad de que cada predio pague la vigencia y convierte el recaudo facturado en recaudo esperado;
- una API REST (FastAPI) y una aplicación web (Dash) para operarlos;
- una exportación congelada del escenario elegido, como insumo para la sustentación ante el Concejo.

**Indicadores.** Dos KPIs que se oponen a propósito: la convergencia del impuesto facturado hacia el pleno y el choque del aumento en los predios de mayor impuesto. Además, una meta de recaudo y dos guardrails: progresividad y legalidad.

**Datos.** El levantamiento catastral en el modelo LADM-COL y la facturación del impuesto predial 2025-2026. Contienen datos personales e identifican al municipio, así que no se publican: el repositorio documenta su estructura y cómo se construye el archivo de análisis.

**Fuera del alcance.** Los avalúos (el producto no los calcula ni los modifica), las PQR de los contribuyentes, el momento del pago, la cartera y sus intereses, y el recaudo diario.

**Entregas.** La primera entrega cubre las actividades 1 a 7: problemática, ideación, aspectos éticos, enfoque analítico, recolección y entendimiento de los datos. La entrega final ([entrega-2/](entrega-2/README.md)) cubre las actividades 8 a 14: preparación de los datos, estrategia de validación, modelos, producto de datos, retroalimentación de la organización y conclusiones.

## Conclusiones (insights)

De la entrega final (secciones 7 y 13 del [reporte](entrega-2/reporte/reporte.pdf) y [notebook 10](entrega-2/notebooks/10-construccion-y-evaluacion-del-modelo.ipynb)):

1. **Se factura la mitad del impuesto pleno.** En 2026 el IPU facturado fue el 48 % del pleno y los límites al aumento vencen en 2027. Con el escenario de transición progresiva llegaría al 71 %, con un aumento mediano de 48 millones de pesos en el 1 % de predios con mayor impuesto (tarifas de referencia, por validar con el acuerdo vigente).
2. **El costo político se decide en pocos predios.** El 1 % de los predios con mayor impuesto factura el 46,8 % del total: el KPI 2 se mide ahí.
3. **Ningún escenario cumple el guardrail de progresividad.** Los deciles 2 y 3 comparten el rango de 0 a 100 millones y el tope de la vivienda de menor avalúo frena al 3: no se corrige con límites, sino rediseñando los rangos bajos.
4. **El historial de pago es la señal más fuerte.** Pagó el 80,3 % de quienes pagaron 2025 y el 0,3 % de quienes no. El *gradient boosting* ordena mejor el riesgo (ROC-AUC de 0,805 frente a 0,761 en prueba) y encuentra al 54 % de los que no pagan, frente al 39 % de la línea base: sirve para priorizar el cobro. Para el recaudo esperado, la tasa de pago por grupo del historial es más precisa ($-0,9$ % frente a $-3,9$ %).
5. **Lo que más falta son datos, no algoritmos.** Fechas de pago y cartera, un identificador anonimizado del dueño, el impuesto liquidado que no cambie con el pago y varias vigencias de historia mejorarían el modelo más que uno más complejo.

**Próximas acciones:** validar el motor con las tarifas del acuerdo vigente, rediseñar los rangos bajos de avalúo y mostrar los rangos como en un acuerdo, como pidió la organización.

## Organización del repositorio

| Carpeta o archivo | Contenido |
| --- | --- |
| [entrega-1/](entrega-1/README.md) | Primera entrega: reporte ([PDF](entrega-1/reporte/reporte.pdf) y fuente en LaTeX), notebook de entendimiento de los datos, video de sustentación ([en YouTube](https://youtu.be/gj6foaegdeE)), guion y diapositivas. La calificación y la retroalimentación de los docentes están en [retroalimentacion.md](entrega-1/retroalimentacion.md) |
| [entrega-2/](entrega-2/README.md) | Entrega final: reporte incremental ([PDF](entrega-2/reporte/reporte.pdf) y fuente en LaTeX), notebooks de preparación, validación y modelado, [producto de datos](entrega-2/producto/README.md) (API y aplicación web), diagramas, bitácora de interacciones con la organización, video de sustentación ([en YouTube](https://youtu.be/OlYGXivMl0o)), guion y diapositivas |
| [datos/](datos/README.md) | Documentación de la base de datos catastral (modelo LADM-COL) que sirve de fuente al proyecto, y los modelos INTERLIS y el diccionario de datos de los que sale su estructura. En [datos/base-podada/](datos/base-podada/README.md): la versión reducida de la base que usa el proyecto, con su diagrama entidad-relación, su [diccionario de datos](datos/base-podada/diccionario-de-datos.md) y el script que la crea. En [datos/predios/](datos/predios/README.md): cómo convertir la base podada en un archivo parquet con un predio por fila y sin datos personales |
| [identidad/](identidad/README.md) | Identidad visual del proyecto (colores, tipografía y logo de la Universidad de los Andes) y el estilo de los reportes y de las gráficas |
| [herramientas_video/](herramientas_video/README.md) | Herramientas y flujo de trabajo para hacer los videos con manim y Gemini TTS |
| [course-contents/](course-contents/README.md) | Material de referencia del curso (no versionado; el README indica qué debe contener) |
| [Proyecto Final.pdf](Proyecto%20Final.pdf) | Enunciado del proyecto |
| [TODO.md](TODO.md) | Pendientes y fechas límite de cada entrega |
| [uso-de-ia/](uso-de-ia/README.md) | Declaración de uso de IA de cada entrega: [primera entrega](uso-de-ia/entrega-1/USO_DE_IA.md) y [entrega final](uso-de-ia/entrega-2/USO_DE_IA.md) |
| `pyproject.toml`, `uv.lock`, `requirements.txt`, `environment.yml` | Entorno de Python |

## Notebooks

Se ejecutan en este orden, con el [entorno de Python](#entorno-de-python) instalado. Leen el archivo `datos/predios/predios.parquet`, que no está en el repositorio porque identifica al municipio. Se descarga del [almacenamiento institucional de la Universidad](https://uniandes-my.sharepoint.com/:u:/r/personal/d_trivino_uniandes_edu_co/Documents/CollegeSemesters/2026_2/Ciencia%20de%20Datos/datasets/predios.parquet?d=w86352a73a04e416d8149f8782df4e840&csf=1&web=1&e=jxKQvW), con acceso restringido a cuentas autorizadas (si no tiene acceso, pídalo al equipo), o se construye a partir de la base podada y del Excel de facturación del impuesto predial, como indica [datos/predios/](datos/predios/README.md#cómo-se-construye).

| Orden | Notebook | Actividad | Estado |
| --- | --- | --- | --- |
| 1 | [entrega-2/notebooks/06-entendimiento-de-los-datos.ipynb](entrega-2/notebooks/06-entendimiento-de-los-datos.ipynb) | 6. Entendimiento de los datos | De la primera entrega, con las mejoras del issue #1; pendiente de aprobación |
| 2 | [entrega-2/notebooks/08-preparacion-de-datos.ipynb](entrega-2/notebooks/08-preparacion-de-datos.ipynb) | 8. Preparación de datos | Completo, pendiente de revisión |
| 3 | [entrega-2/notebooks/09-estrategia-de-validacion.ipynb](entrega-2/notebooks/09-estrategia-de-validacion.ipynb) | 9. Estrategia de validación | Completo, pendiente de revisión |
| 4 | [entrega-2/notebooks/10-construccion-y-evaluacion-del-modelo.ipynb](entrega-2/notebooks/10-construccion-y-evaluacion-del-modelo.ipynb) | 10. Construcción y evaluación del modelo | En curso: línea base, regresión logística y árbol listos; faltan el *gradient boosting* y la elección del modelo |

El notebook 06 es la copia, para la entrega final, del que se entregó en la primera ([entrega-1/notebooks/](entrega-1/notebooks/06-entendimiento-de-los-datos.ipynb)), que queda como se entregó. Los notebooks 08 a 10 se pasan archivos entre sí (ver [entrega-2/](entrega-2/README.md#notebooks)): cada uno lee lo que escribe el anterior, y ninguno de esos archivos se sube al repositorio.

Se abren con JupyterLab (`uv run jupyter lab`) o con VS Code y se ejecutan de arriba abajo. También desde la terminal, en la raíz del repositorio:

```bash
uv run jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.record_timing=False entrega-2/notebooks/06-entendimiento-de-los-datos.ipynb
for n in 08-preparacion-de-datos 09-estrategia-de-validacion 10-construccion-y-evaluacion-del-modelo; do
  uv run jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.record_timing=False entrega-2/notebooks/$n.ipynb
done
```

El producto de datos (API y aplicación web) se ejecuta como indica [entrega-2/producto/](entrega-2/producto/README.md#cómo-se-ejecuta-localmente) y se despliega con Docker, localmente o en Google Cloud Run, como indica [entrega-2/producto/despliegue/](entrega-2/producto/despliegue/README.md).

## Entorno de Python

Python 3.12. Los archivos del entorno están en la raíz del repositorio: [pyproject.toml](pyproject.toml) declara las dependencias, `uv.lock` fija sus versiones exactas para uv, [requirements.txt](requirements.txt) es para pip y [environment.yml](environment.yml) para conda.
