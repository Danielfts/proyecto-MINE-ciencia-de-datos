# Imagen del producto de datos: la API (FastAPI) y la aplicación web (Dash).
#
# Sigue la guía de Docker del curso
# (https://datascience-uniandes.github.io/PracticasMachineLearning/ayudas/docker/)
# con una diferencia: no instala requirements.txt completo, que trae el entorno de
# los notebooks y de los videos (Jupyter, manim y sus librerías nativas), sino solo
# los paquetes del producto, con las versiones exactas que fija requirements.txt
# (se usa como archivo de restricciones, -c).
#
# El contexto de construcción es la raíz del repositorio y Dockerfile.dockerignore deja
# pasar solo lo que la imagen necesita. Tiene dos variantes (--target):
#
#   producto    sin datos ni modelo: se montan en solo lectura, desde carpetas locales
#               (docker-compose.yml) o desde un bucket privado (Cloud Run)
#   sinteticos  la misma imagen con datos sintéticos y el árbol entrenado con ellos,
#               para desplegar sin los datos reales
FROM python:3.12-slim AS producto

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# curl, para los healthchecks de docker-compose.yml
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Las dependencias van antes que el código para que Docker reutilice la capa
COPY requirements.txt .
RUN pip install --no-cache-dir -c requirements.txt \
        fastapi uvicorn dash plotly requests numpy pandas pyarrow scikit-learn joblib

# Misma estructura de carpetas que el repositorio: el código ubica los datos y el
# modelo con rutas relativas a la raíz, que aquí es /app
COPY entrega-2/producto/*.py entrega-2/producto/

RUN useradd -u 1000 -m appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000 8050

# Por defecto arranca la API; la aplicación se arranca con otro comando
# (python entrega-2/producto/app.py)
CMD ["uvicorn", "api:app", "--app-dir", "entrega-2/producto", "--host", "0.0.0.0", "--port", "8000"]


FROM producto AS sinteticos

# datos_sinteticos.py toma de construir.py el esquema exacto del parquet real. Los datos
# y el modelo quedan donde el producto los busca por defecto, así que no hacen falta
# variables de entorno.
RUN mkdir -p datos/predios
COPY --chown=appuser:appuser datos/predios/construir.py datos/predios/
RUN python entrega-2/producto/datos_sinteticos.py datos/predios/predios.parquet \
    && python entrega-2/producto/entrenar_arbol.py
