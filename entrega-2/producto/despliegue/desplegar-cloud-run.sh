#!/usr/bin/env bash
# Despliega el producto de datos en Google Cloud Run: un solo servicio, con una URL, en el
# que la aplicación web (Dash) recibe las peticiones y la API (FastAPI) corre a su lado como
# contenedor auxiliar, sin quedar expuesta. La imagen se construye en Cloud Build, así que
# el equipo desde el que se corre solo necesita gcloud, no Docker. Instrucciones completas
# en README.md, en esta misma carpeta.
#
# Desde la raíz del repositorio, en Cloud Shell o en un equipo con gcloud autenticado:
#
#   PROYECTO=<id-del-proyecto> entrega-2/producto/despliegue/desplegar-cloud-run.sh
#
# Variables (entre corchetes, el valor por defecto):
#   PROYECTO   proyecto de Google Cloud, con facturación activa (obligatoria)
#   REGION     región de Cloud Run y de Artifact Registry               [us-east1]
#   SERVICIO   nombre del servicio y de su cuenta de servicio           [transicion-predial]
#   DATOS      sinteticos: la imagen trae datos falsos y su modelo      [sinteticos]
#              reales: lee los datos y el modelo de un bucket privado
#   BUCKET     bucket con predios.parquet, modelo.joblib y modelo.meta.json en la raíz
#              (obligatoria con DATOS=reales)
#   PUBLICO    si: cualquiera con la URL abre la aplicación; no: solo cuentas con permiso
#              [si con datos sintéticos, no con datos reales]
#   SIMULAR    si: muestra lo que haría, sin tocar Google Cloud          [no]
set -euo pipefail

PROYECTO="${PROYECTO:-}"
REGION="${REGION:-us-east1}"
SERVICIO="${SERVICIO:-transicion-predial}"
DATOS="${DATOS:-sinteticos}"
BUCKET="${BUCKET:-}"
SIMULAR="${SIMULAR:-no}"
REPOSITORIO="transicion-predial"  # en Artifact Registry
ETIQUETA="$(date -u +%Y%m%d-%H%M%S)"

CARPETA="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "$CARPETA/../../.." && pwd)"

fallar() { echo "Error: $*" >&2; exit 1; }
paso() { printf '\n==> %s\n' "$*"; }

# Corre gcloud o, con SIMULAR=si, solo muestra el comando
gc() {
  if [[ "$SIMULAR" == "si" ]]; then
    printf '    gcloud'
    printf ' %q' "$@"
    printf '\n'
  else
    gcloud "$@"
  fi
}

# Si un recurso ya existe en Google Cloud (en la simulación se asume que no)
existe() {
  [[ "$SIMULAR" != "si" ]] && gcloud "$@" >/dev/null 2>&1
}

[[ -n "$PROYECTO" ]] || fallar "falta PROYECTO, el id del proyecto de Google Cloud (ver README.md)"
case "$DATOS" in
  sinteticos)
    VARIANTE="sinteticos"
    PUBLICO="${PUBLICO:-si}"
    ;;
  reales)
    [[ -n "$BUCKET" ]] || fallar "con DATOS=reales hace falta BUCKET, el bucket con los datos (ver README.md)"
    VARIANTE="producto"
    PUBLICO="${PUBLICO:-no}"
    ;;
  *)
    fallar "DATOS debe ser sinteticos o reales, no '$DATOS'"
    ;;
esac
[[ "$PUBLICO" == "si" || "$PUBLICO" == "no" ]] || fallar "PUBLICO debe ser si o no, no '$PUBLICO'"
if [[ "$SIMULAR" != "si" ]]; then
  command -v gcloud >/dev/null 2>&1 \
    || fallar "no se encontró gcloud: use Cloud Shell o instale Google Cloud CLI (ver README.md)"
fi

IMAGEN="$REGION-docker.pkg.dev/$PROYECTO/$REPOSITORIO/producto:$VARIANTE-$ETIQUETA"
CUENTA="$SERVICIO@$PROYECTO.iam.gserviceaccount.com"
TRABAJO="$(mktemp -d "${TMPDIR:-/tmp}/transicion-predial.XXXXXX")"
if [[ "$SIMULAR" != "si" ]]; then
  trap 'rm -rf "$TRABAJO"' EXIT
fi

echo "Proyecto $PROYECTO · región $REGION · servicio $SERVICIO · datos $DATOS · público $PUBLICO"
if [[ "$SIMULAR" == "si" ]]; then
  echo "Simulación: se muestran los comandos, pero no se ejecuta nada en Google Cloud."
fi

paso "Habilitando Cloud Run, Artifact Registry y Cloud Build"
gc services enable run.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com \
  --project "$PROYECTO"

paso "Repositorio de imágenes $REPOSITORIO en Artifact Registry"
if ! existe artifacts repositories describe "$REPOSITORIO" --location "$REGION" --project "$PROYECTO"; then
  gc artifacts repositories create "$REPOSITORIO" --repository-format docker --location "$REGION" \
    --description "Imágenes del producto de datos" --project "$PROYECTO"
fi

paso "Construyendo la imagen (variante $VARIANTE) en Cloud Build"
# Contexto mínimo: solo lo que copia el Dockerfile. Así nunca se suben los datos reales,
# el modelo ni .env, aunque estén en este equipo.
CONTEXTO="$TRABAJO/contexto"
mkdir -p "$CONTEXTO/entrega-2/producto/despliegue" "$CONTEXTO/datos/predios"
cp "$RAIZ/requirements.txt" "$CONTEXTO/"
cp "$RAIZ"/entrega-2/producto/*.py "$CONTEXTO/entrega-2/producto/"
cp "$CARPETA/Dockerfile" "$CARPETA/Dockerfile.dockerignore" "$CARPETA/cloudbuild.yaml" \
  "$CONTEXTO/entrega-2/producto/despliegue/"
cp "$RAIZ/datos/predios/construir.py" "$CONTEXTO/datos/predios/"
gc builds submit "$CONTEXTO" --config "$CONTEXTO/entrega-2/producto/despliegue/cloudbuild.yaml" \
  --substitutions "_IMAGEN=$IMAGEN,_VARIANTE=$VARIANTE" --project "$PROYECTO"

paso "Cuenta de servicio $CUENTA"
if ! existe iam service-accounts describe "$CUENTA" --project "$PROYECTO"; then
  gc iam service-accounts create "$SERVICIO" --display-name "Producto de datos en Cloud Run" \
    --project "$PROYECTO"
fi
if [[ "$DATOS" == "reales" ]]; then
  # Solo lectura sobre el bucket de los datos, y ningún otro permiso
  gc storage buckets add-iam-policy-binding "gs://$BUCKET" --member "serviceAccount:$CUENTA" \
    --role roles/storage.objectViewer --project "$PROYECTO"
fi

paso "Desplegando el servicio $SERVICIO en Cloud Run"
SERVICIO_YAML="$TRABAJO/cloud-run.yaml"
if [[ "$DATOS" == "reales" ]]; then
  lineas_datos='s/[[:space:]]*# datos-reales$//'
else
  lineas_datos='/# datos-reales$/d'
fi
sed -e "$lineas_datos" -e "s|__SERVICIO__|$SERVICIO|g" -e "s|__IMAGEN__|$IMAGEN|g" \
  -e "s|__CUENTA__|$CUENTA|g" -e "s|__BUCKET__|$BUCKET|g" "$CARPETA/cloud-run.yaml" > "$SERVICIO_YAML"
gc run services replace "$SERVICIO_YAML" --region "$REGION" --project "$PROYECTO"

paso "Acceso"
if [[ "$PUBLICO" == "si" ]]; then
  if ! gc run services add-iam-policy-binding "$SERVICIO" --region "$REGION" --member allUsers \
      --role roles/run.invoker --project "$PROYECTO"; then
    echo "Aviso: no se pudo abrir el servicio al público (puede impedirlo una política de la organización)."
    PUBLICO="no"
  fi
elif [[ "$SIMULAR" == "si" ]]; then
  gc run services remove-iam-policy-binding "$SERVICIO" --region "$REGION" --member allUsers \
    --role roles/run.invoker --project "$PROYECTO"
else
  # Si un despliegue anterior lo dejó público, deja de serlo
  gcloud run services remove-iam-policy-binding "$SERVICIO" --region "$REGION" --member allUsers \
    --role roles/run.invoker --project "$PROYECTO" >/dev/null 2>&1 || true
fi

if [[ "$SIMULAR" == "si" ]]; then
  printf '\nSimulación terminada.\n  Servicio que se desplegaría: %s\n  Contexto de construcción: %s\n' \
    "$SERVICIO_YAML" "$CONTEXTO"
  exit 0
fi

URL="$(gcloud run services describe "$SERVICIO" --region "$REGION" --project "$PROYECTO" \
  --format 'value(status.url)')"
echo
if [[ "$PUBLICO" == "si" ]]; then
  echo "Listo. Aplicación en $URL"
else
  echo "Listo. El servicio es privado ($URL). Se abre desde un equipo con gcloud con:"
  echo "  gcloud run services proxy $SERVICIO --region $REGION --project $PROYECTO --port 8050"
  echo "y luego en http://localhost:8050"
fi
