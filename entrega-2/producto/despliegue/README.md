# Despliegue del producto de datos

El producto (la API y la aplicación web) se despliega en contenedores Docker: en un equipo con Docker Compose o en Google Cloud Run. Los dos usan la misma imagen ([Dockerfile](Dockerfile)), que trae el código pero no los datos ni el modelo: `predios.parquet` identifica al municipio y no se publica (ver [datos/predios/](../../../datos/predios/README.md)). Para desplegar sin ellos, la variante `sinteticos` de la imagen trae datos falsos con la estructura exacta del archivo real, generados por [datos_sinteticos.py](../datos_sinteticos.py), y el árbol de decisión provisional entrenado con ellos. Las cifras que muestra el producto con esos datos no describen al municipio.

| Archivo | Uso |
| --- | --- |
| [Dockerfile](Dockerfile) | Imagen del producto, con dos variantes: `producto` (sin datos) y `sinteticos` |
| [Dockerfile.dockerignore](Dockerfile.dockerignore) | Deja entrar a la imagen solo `requirements.txt`, el código del producto y el esquema del parquet |
| [docker-compose.yml](docker-compose.yml) | Despliegue local con los datos y el modelo reales, montados en solo lectura |
| [docker-compose.sinteticos.yml](docker-compose.sinteticos.yml) | Despliegue local con datos sintéticos |
| [desplegar-cloud-run.sh](desplegar-cloud-run.sh) | Construye la imagen en Cloud Build y despliega el servicio en Cloud Run |
| [cloud-run.yaml](cloud-run.yaml) | Plantilla del servicio de Cloud Run |
| [cloudbuild.yaml](cloudbuild.yaml) | Construcción de la imagen en Cloud Build |

## En un equipo, con Docker

Los comandos van desde la raíz del repositorio. Solo hace falta Docker: las dependencias se instalan dentro de la imagen. Con podman en lugar de Docker, `Dockerfile.dockerignore` no se aplica solo: al construir hay que pasar `--ignorefile entrega-2/producto/despliegue/Dockerfile.dockerignore`.

**Con datos sintéticos**, sin nada más:

```bash
docker compose -f entrega-2/producto/despliegue/docker-compose.yml -f entrega-2/producto/despliegue/docker-compose.sinteticos.yml up --build -d
```

**Con los datos reales**: se ubica `predios.parquet` en `datos/predios/` (el [README principal](../../../README.md#notebooks) dice cómo obtenerlo), se entrena el modelo provisional, que queda en `entrega-2/producto/artefactos/`, y se levanta el producto:

```bash
docker compose -f entrega-2/producto/despliegue/docker-compose.yml build
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/repo" -w /repo transicion-predial-api python entrega-2/producto/entrenar_arbol.py
docker compose -f entrega-2/producto/despliegue/docker-compose.yml up -d
```

La aplicación queda en http://127.0.0.1:8050 y la API en http://127.0.0.1:8000/docs, solo para este equipo. Se detiene con `down` y los mismos archivos `-f` con que se levantó:

```bash
docker compose -f entrega-2/producto/despliegue/docker-compose.yml -f entrega-2/producto/despliegue/docker-compose.sinteticos.yml down
```

## En Google Cloud Run

Un solo servicio, con una URL: la aplicación web recibe las peticiones y la API corre a su lado como contenedor auxiliar (*sidecar*) en `localhost:8000`, sin quedar expuesta a internet. Sin tráfico, el servicio escala a cero (la primera visita después de un rato tarda unos segundos más, mientras arrancan los contenedores) y nunca pasa de 3 instancias.

[desplegar-cloud-run.sh](desplegar-cloud-run.sh) hace todo: habilita las APIs, crea el repositorio de imágenes en Artifact Registry, construye la imagen en Cloud Build (no hace falta Docker en el equipo), crea para el servicio una cuenta de servicio propia y lo despliega. A Cloud Build solo sube los archivos que copia el Dockerfile, así que nunca envía los datos reales ni `.env`, aunque estén en el equipo.

**Qué se necesita**

- Un proyecto de Google Cloud con facturación activa, en el que se tenga el rol de propietario (o permisos para habilitar APIs y para administrar Artifact Registry, Cloud Build, cuentas de servicio y Cloud Run).
- `gcloud` autenticado. Lo más simple es [Cloud Shell](https://shell.cloud.google.com), que ya trae `gcloud`, `git` y `bash`, y es la opción recomendada desde Windows. En otro equipo hay que instalar [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) y correr `gcloud auth login`.

**Con datos sintéticos.** El servicio queda público: cualquiera con la URL abre la aplicación.

```bash
git clone https://github.com/Danielfts/proyecto-MINE-ciencia-de-datos.git
cd proyecto-MINE-ciencia-de-datos
PROYECTO=<id-del-proyecto> entrega-2/producto/despliegue/desplegar-cloud-run.sh
```

Al terminar imprime la URL.

**Con los datos reales.** Los datos y el modelo van en un bucket privado, que la API monta en solo lectura, y el servicio queda privado: solo lo abren las cuentas con permiso en el proyecto. Primero se crea el bucket y se suben los archivos, desde un equipo que los tenga (el modelo se entrena como en el despliegue local):

```bash
gcloud storage buckets create gs://<bucket> --location us-east1 --uniform-bucket-level-access --public-access-prevention --project <id-del-proyecto>
gcloud storage cp datos/predios/predios.parquet entrega-2/producto/artefactos/modelo.joblib entrega-2/producto/artefactos/modelo.meta.json gs://<bucket>/
```

Luego se despliega:

```bash
DATOS=reales BUCKET=<bucket> PROYECTO=<id-del-proyecto> entrega-2/producto/despliegue/desplegar-cloud-run.sh
```

Y se abre desde un equipo con `gcloud`, en http://localhost:8050:

```bash
gcloud run services proxy transicion-predial --region us-east1 --project <id-del-proyecto> --port 8050
```

**Variables del script**

| Variable | Valor por defecto | Uso |
| --- | --- | --- |
| `PROYECTO` | (obligatoria) | Id del proyecto de Google Cloud |
| `REGION` | `us-east1` | Región de Cloud Run y de Artifact Registry |
| `SERVICIO` | `transicion-predial` | Nombre del servicio y de su cuenta de servicio |
| `DATOS` | `sinteticos` | `sinteticos` o `reales` |
| `BUCKET` | | Bucket con `predios.parquet`, `modelo.joblib` y `modelo.meta.json` en la raíz; obligatoria con `DATOS=reales` |
| `PUBLICO` | `si` con datos sintéticos, `no` con reales | `si`: cualquiera con la URL abre la aplicación |
| `SIMULAR` | `no` | `si`: muestra los comandos y el servicio que desplegaría, sin tocar Google Cloud |

Antes del primer despliegue conviene revisar qué va a hacer:

```bash
SIMULAR=si PROYECTO=<id-del-proyecto> entrega-2/producto/despliegue/desplegar-cloud-run.sh
```

**Si la construcción falla por permisos.** En proyectos nuevos, Cloud Build usa la cuenta de servicio predeterminada de Compute Engine, que puede no tener permiso para subir la imagen ni para escribir registros. Se le dan con:

```bash
NUMERO=$(gcloud projects describe <id-del-proyecto> --format 'value(projectNumber)')
gcloud projects add-iam-policy-binding <id-del-proyecto> --member "serviceAccount:$NUMERO-compute@developer.gserviceaccount.com" --role roles/artifactregistry.writer
gcloud projects add-iam-policy-binding <id-del-proyecto> --member "serviceAccount:$NUMERO-compute@developer.gserviceaccount.com" --role roles/logging.logWriter
```

**Para borrar todo** (el servicio, las imágenes, la cuenta de servicio y, si se desplegó con datos reales, el bucket con los datos y el modelo):

```bash
gcloud run services delete transicion-predial --region us-east1 --project <id-del-proyecto>
gcloud artifacts repositories delete transicion-predial --location us-east1 --project <id-del-proyecto>
gcloud iam service-accounts delete transicion-predial@<id-del-proyecto>.iam.gserviceaccount.com --project <id-del-proyecto>
gcloud storage rm --recursive gs://<bucket>   # solo con datos reales
```

Si el proyecto de Google Cloud se creó solo para esta prueba, lo más simple es borrar el proyecto completo (`gcloud projects delete <id-del-proyecto>`).

**Limitaciones.** La aplicación Dash corre con el servidor de Flask, suficiente para una demostración con pocos usuarios a la vez; para un uso mayor convendría servirla con gunicorn. En Cloud Run la API no queda expuesta: su documentación interactiva (`/docs`) se consulta en el despliegue local.
