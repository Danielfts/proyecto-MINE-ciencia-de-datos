"""Genera un predios.parquet sintético: la estructura del archivo real, con datos falsos.

El archivo real (datos/predios/predios.parquet) no está en el repositorio: identifica al
municipio y se comparte por un canal privado. Sin él, la API responde "Datos no
disponibles". Este script crea un archivo falso con el esquema exacto del real (el de
datos/predios/construir.py, que se importa y valida cada fila) y con valores de los
dominios del diccionario de datos (datos/predios/diccionario/), para desplegar y probar el
producto sin los datos.

Todo es aleatorio: ningún valor sale de los datos reales. Las proporciones por condición de
propiedad, las tasas de pago y los rangos siguen las cifras agregadas que ya publican el
diccionario y datos/predios/README.md. El IPU facturado de 2026 se calcula con las tarifas
de referencia del motor (cerca de la mitad del impuesto pleno), y el pago depende del
historial de 2025, del avalúo, de la visita, del dueño y del edificio, para que el modelo
tenga algo que aprender. Las cifras que muestre el producto con este archivo no describen
al municipio.

La variante «sinteticos» de la imagen del producto lo corre al construirse (ver
despliegue/README.md). Para generar el archivo aparte, desde la raíz del repositorio y con
la imagen del producto:

    docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/repo" -w /repo \\
        transicion-predial-api python entrega-2/producto/datos_sinteticos.py

Escribe datos/sinteticos/predios.parquet. La carpeta datos/sinteticos/ no se versiona.
"""

from __future__ import annotations

import argparse
import string
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

import motor
import preparacion as prep

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "datos" / "predios"))
import construir  # noqa: E402  el esquema fijo del parquet real

CARPETA_SINTETICOS = RAIZ / "datos" / "sinteticos"
SALIDA_POR_DEFECTO = CARPETA_SINTETICOS / "predios.parquet"
SEMILLA = 2027
MINIMO_PREDIOS = 2_000  # menos no alcanza para el árbol (min_samples_leaf=300)

DESCRIPCION = (
    "DATOS SINTÉTICOS: predios falsos con la estructura de datos/predios/predios.parquet, "
    "generados por entrega-2/producto/datos_sinteticos.py. No describen al municipio."
)

CAMPOS = [nombre for nombre, _ in construir.CAMPOS_CATASTRO]

# Predios por condición en el archivo real (diccionario de datos y datos/predios/README.md).
# Se escalan al número de predios pedido.
PREDIOS_POR_CONDICION = {
    "PH.Matriz": 763,
    "PH.Unidad_Predial": 11_051,
    "Condominio.Matriz": 91,
    "Condominio.Unidad_Predial": 2_351,
    "Parque_Cementerio.Matriz": 1,
    "Parque_Cementerio.Unidad_Predial": 1_284,
    "NPH": 5_907,
    "Informal": 589,
    "Bien_Uso_Publico": 124,
    "Via": 59,
}

# Dueños con 10 predios o más. El producto los reconoce por max_predios_mismo_titular para
# partir los datos por dueño, así que cada uno tiene un número de predios distinto.
PREDIOS_DUENOS_GRANDES = [770, 412, 230, 151, 96, 64, 41, 33, 27, 22, 18, 15, 13, 12, 11, 10]

# Tasas de pago del archivo real (datos/predios/README.md)
TASA_PAGO_2025 = 12_540 / (12_540 + 2_813)  # entre los facturados con vigencia 2025
TASA_PAGO_2026 = 12_266 / 19_332  # entre los facturados

# Probabilidad de que un predio no se facture, por condición (datos/predios/README.md)
NO_FACTURADO = {
    "PH.Matriz": 1.0,
    "Condominio.Matriz": 1.0,
    "Parque_Cementerio.Matriz": 1.0,
    "Parque_Cementerio.Unidad_Predial": 1.0,
    "NPH": 0.084,
    "Informal": 0.24,
    "PH.Unidad_Predial": 0.008,
    "Condominio.Unidad_Predial": 0.008,
    "Via": 0.035,
    "Bien_Uso_Publico": 0.0,
}

# Códigos que no existen: 00 y 000 no son un departamento ni un municipio del DANE
DEPARTAMENTO, MUNICIPIO, CODIGO_ORIP = "00", "000", "000"
CODIGO_CONDICION = {"NPH": "0", "Bien_Uso_Publico": "3", "Via": "4",
                    "Parque_Cementerio": "7", "Condominio": "8", "PH": "9"}
MANZANAS_URBANAS, VEREDAS = 62, 8

INICIO_VISITAS, FIN_VISITAS = date(2025, 7, 18), date(2026, 2, 16)
FECHA_VISITA_CENTINELA = "2025-07-18"  # la fecha más repetida; el producto la trata como faltante
FECHA_SIN_DATO = "1900-01-01"

# Valores de los dominios (sección 5 del diccionario), con pesos aproximados
DESTINOS = {
    ("PH.Matriz", None): {"Habitacional": 85, "Comercial": 15},
    ("PH.Unidad_Predial", None): {"Habitacional": 82, "Comercial": 15, "Institucional": 1,
                                  "Educativo": 1, "Industrial": 1},
    ("Condominio.Matriz", None): {"Habitacional": 90, "Recreacional": 10},
    ("Condominio.Unidad_Predial", None): {"Habitacional": 85, "Lote_Urbanizado_No_Construido": 10,
                                          "Comercial": 3, "Recreacional": 2},
    ("Parque_Cementerio.Matriz", None): {"Servicios_Funerarios": 1},
    ("Parque_Cementerio.Unidad_Predial", None): {"Servicios_Funerarios": 1},
    ("NPH", "01"): {"Habitacional": 62, "Comercial": 14, "Lote_Urbanizado_No_Construido": 8,
                    "Lote_Urbanizable_No_Urbanizado": 4, "Industrial": 3, "Institucional": 2,
                    "Educativo": 2, "Religioso": 1, "Salubridad": 1, "Cultural": 1,
                    "Recreacional": 1, "Infraestructura_Transporte": 1},
    ("NPH", "00"): {"Agricola": 30, "Agropecuario": 18, "Habitacional": 17, "Pecuario": 8,
                    "Forestal": 6, "Lote_No_Urbanizable": 5, "Agroforestal": 4, "Recreacional": 3,
                    "Agroindustrial": 2, "Infraestructura_Hidraulica": 2,
                    "Infraestructura_Asociada_Produccion_Agropecuaria": 2, "Comercial": 2,
                    "Infraestructura_Saneamiento_Basico": 1},
    ("Informal", None): {"Habitacional": 85, "Comercial": 10, "Agricola": 5},
    ("Bien_Uso_Publico", None): {"Uso_Publico": 70, "Educativo": 10, "Institucional": 10,
                                 "Recreacional": 10},
    ("Via", None): {"Uso_Publico": 1},
}
RESULTADOS_VISITA = {"Incompleto": 45, "Exitoso": 35, "No_Permitieron_Acceso": 8,
                     "No_Hay_Nadie": 6, "Sin_Visita": 4, "Zona_Dificil_Acceso": 1.5,
                     "Menor_Edad": 0.5}
NOVEDADES = {"Cambio_Numero_Predial": 70, "Predio_Nuevo": 15, "Desenglobe": 10,
             "Cancelacion": 3, "Englobe": 2}
DERECHOS = {"Dominio": 93, "Ocupacion": 4, "Posesion": 3}
FUENTES = {"Documento_Publico.Escritura_Publica": 78, "Sin_Documento": 10,
           "Documento_Publico.Sentencia_Judicial": 5, "Documento_Publico.Acto_Administrativo": 4,
           "Documento_Privado": 3}
PRINCIPALES = {"Documento": 90, "Otro": 8, "Imagen": 2}
AGRUPACIONES = {"Grupo_Civil": 85, "Grupo_Mixto": 10, "Grupo_Empresarial": 5}
ENTES_EMISORES = ["Notaría Primera", "Notaría Segunda", "Notaría Única",
                  "Juzgado Civil Municipal", "Alcaldía Municipal"]
OBSERVACIONES = ["Predio visitado", "Construcción en buen estado", "Sin novedades en campo",
                 "Se requiere actualizar el área"]

TIPO_UNIDAD = {
    "Habitacional": "Residencial", "Comercial": "Comercial", "Industrial": "Industrial",
    "Agroindustrial": "Industrial", "Educativo": "Institucional", "Institucional": "Institucional",
    "Religioso": "Institucional", "Salubridad": "Institucional", "Cultural": "Institucional",
    "Uso_Publico": "Institucional", "Servicios_Funerarios": "Institucional",
}  # los demás destinos (agropecuarios, recreacional, infraestructura): Residencial
USOS = {
    ("Residencial", False): {"Vivienda_Hasta_3_Pisos": 80, "Apartamentos_4_y_mas_pisos": 8,
                             "Vivienda_Recreacional": 6, "Vivienda_Colonial": 4,
                             "Garajes_Cubiertos": 2},
    ("Residencial", True): {"Vivienda_Hasta_3_Pisos_En_PH": 45,
                            "Apartamentos_4_y_mas_pisos_en_PH": 40,
                            "Vivienda_Recreacional_En_PH": 10, "Depositos_Lockers": 5},
    ("Comercial", False): {"Comercio": 60, "Oficinas_Consultorios": 20, "Restaurantes": 10,
                           "Bodegas_Comerciales_Grandes_Almacenes": 5, "Hoteles": 3,
                           "Parqueaderos": 2},
    ("Comercial", True): {"Comercio_en_PH": 50, "Oficinas_Consultorios_en_PH": 35,
                          "Parqueaderos_en_PH": 10, "Bodegas_Comerciales_en_PH": 5},
    ("Industrial", False): {"Industrias": 40, "Bodega_Casa_Bomba": 30, "Talleres": 30},
    ("Industrial", True): {"Industrias_en_PH": 60, "Bodegas_Casa_Bomba_en_PH": 40},
    ("Institucional", False): {"Aulas_de_Clases": 35, "Iglesia": 25,
                               "Colegio_y_Universidades": 15, "Puestos_de_Salud": 10,
                               "Unidad_Deportiva": 10, "Biblioteca": 5},
    ("Institucional", True): {"Aulas_de_Clases": 50, "Puestos_de_Salud": 50},
    ("Anexo", False): {"Ramadas_Cobertizos_Caneyes": 40, "Marquesinas_Patios_Cubiertos": 20,
                       "Establos_Pesebreras_Caballerizas": 10, "Galpones_Gallineros": 10,
                       "Piscinas": 8, "Tanques": 7, "Kioscos": 5},
}
AREA_UNIDAD = {"Residencial": 85.0, "Comercial": 110.0, "Industrial": 300.0,
               "Institucional": 250.0, "Anexo": 25.0}  # m², medianas

# Avalúo mediano por grupo tarifario del motor, en pesos
MEDIANA_AVALUO = {
    "Urbano habitacional": 95e6,
    "Industrial y comercial": 210e6,
    "Lotes": 55e6,
    "Rural habitacional": 70e6,
    "Agropecuario": 130e6,
    "Otros usos": 160e6,
}


def sigmoide(x):
    return 1.0 / (1.0 + np.exp(-x))


def calibrar(x: np.ndarray, objetivo: float) -> float:
    """Intercepto con el que la probabilidad media de sigmoide(intercepto + x) es el objetivo."""
    bajo, alto = -20.0, 20.0
    for _ in range(60):
        medio = (bajo + alto) / 2
        if sigmoide(medio + x).mean() < objetivo:
            bajo = medio
        else:
            alto = medio
    return (bajo + alto) / 2


def repartir(conteos: dict[str, int], total: int) -> dict[str, int]:
    """Escala los conteos al total pedido (resto mayor), con una matriz por cada tipo de PH."""
    escala = total / sum(conteos.values())
    exactos = {k: v * escala for k, v in conteos.items()}
    enteros = {k: int(x) for k, x in exactos.items()}
    sobran = total - sum(enteros.values())
    for k in sorted(exactos, key=lambda k: exactos[k] - enteros[k], reverse=True)[:sobran]:
        enteros[k] += 1
    for tipo in ("PH", "Condominio", "Parque_Cementerio"):
        if enteros[f"{tipo}.Unidad_Predial"] and not enteros[f"{tipo}.Matriz"]:
            enteros[f"{tipo}.Matriz"] = 1
            enteros[f"{tipo}.Unidad_Predial"] -= 1
    return enteros


def tarifa_referencia(avaluo: np.ndarray, grupo: np.ndarray) -> np.ndarray:
    """Tarifa (por mil) de referencia 2026 del motor para cada predio."""
    tarifa = np.zeros(len(avaluo))
    for destino, valores in motor.TARIFAS_REFERENCIA_2026.items():
        for (desde, hasta), valor in zip(motor.RANGOS_AVALUO_DEFECTO, valores):
            en_rango = (grupo == destino) & (avaluo >= desde)
            if hasta is not None:
                en_rango &= avaluo < hasta
            tarifa[en_rango] = valor
    return tarifa


class Generador:
    def __init__(self, semilla: int):
        self.rng = np.random.default_rng(semilla)
        self.predios: list[dict] = []
        self.contador = {"predio": 0, "terreno": 0, "construccion": 0, "unidad": 0}
        self.terrenos: dict[tuple[str, str], int] = {}
        self.dueno_de: dict[int, str] = {}  # posición del predio → dueño grande (latente)

    # --- Utilidades -------------------------------------------------------------------

    def nuevo(self, que: str) -> int:
        self.contador[que] += 1
        return self.contador[que]

    def elegir(self, opciones: dict[str, float]) -> str:
        claves = list(opciones)
        pesos = np.fromiter(opciones.values(), dtype=float)
        return claves[self.rng.choice(len(claves), p=pesos / pesos.sum())]

    def lognormal(self, mediana: float, sigma: float) -> float:
        return float(mediana * self.rng.lognormal(0.0, sigma))

    def fecha(self, desde: date, hasta: date) -> str:
        dias = int(self.rng.integers(0, (hasta - desde).days + 1))
        return (desde + timedelta(days=dias)).isoformat()

    def anio(self) -> int:
        if self.rng.random() < 0.08:
            return 2000  # valor sospechoso que el notebook 08 trata como faltante
        return int(max(1930, 2025 - self.rng.gamma(2.0, 11.0)))

    def ubicacion(self, zona: str) -> tuple[str, str]:
        """Una manzana (urbana) o vereda (rural) y el siguiente número de terreno libre."""
        maximo = MANZANAS_URBANAS if zona == "01" else VEREDAS
        manzana = f"{int(self.rng.integers(1, maximo + 1)):04d}"
        numero = self.terrenos.get((zona, manzana), 0) + 1
        self.terrenos[(zona, manzana)] = numero
        return manzana, f"{numero:04d}"

    # --- Estructuras ------------------------------------------------------------------

    def geometria(self, area: float) -> dict:
        area = area * self.rng.uniform(0.97, 1.03)
        perimetro = 4.0 * np.sqrt(area) * self.rng.uniform(1.0, 1.4)
        return {
            "area_geometrica": round(float(area), 2),
            "perimetro": round(float(perimetro), 2),
            "compacidad": round(float(4 * np.pi * area / perimetro**2), 4),
            "n_vertices": int(self.rng.integers(4, 40)),
            "n_poligonos": 1 if self.rng.random() > 0.01 else 2,
            "geometria_valida": bool(self.rng.random() > 0.002),
        }

    def terreno(self, area: float) -> dict:
        return {"id_terreno": self.nuevo("terreno"), "area_terreno": round(area, 2),
                **self.geometria(area)}

    def unidad(self, id_construccion: int, letra: str, tipo: str, uso: str, planta: int,
               plantas: int, anio: int, area: float, privada: bool,
               tipo_planta: str = "Piso") -> dict:
        return {
            "id_unidad": self.nuevo("unidad"),
            "id_construccion": id_construccion,
            "identificador": letra,
            "tipo_unidad_construccion": tipo,
            "uso": f"{tipo}.{uso}",
            "tipo_planta": tipo_planta,
            "planta_ubicacion": planta,
            "total_plantas": plantas,
            "anio_construccion": anio,
            "area_construida": round(area, 2),
            # En PH y condominio el área va en area_privada_construida (diccionario)
            "area_construida_caracteristicas": 0.0 if privada else round(area, 2),
            "area_privada_construida": (round(area * self.rng.uniform(0.85, 0.98), 2)
                                        if privada else None),
            "altura": int(self.rng.integers(2, 4)),
            "observaciones": None,
            **self.geometria(area),
        }

    def construccion(self, id_construccion: int, letra: str, pisos: int, area: float) -> dict:
        return {
            "id_construccion": id_construccion,
            "identificador": letra,
            # 99 es un valor sin sentido que el notebook 08 limpia
            "total_pisos": 99 if self.rng.random() < 0.005 else pisos,
            "total_sotanos": int(self.rng.random() < 0.03),
            "total_mezanines": int(self.rng.random() < 0.03),
            "total_semisotanos": int(self.rng.random() < 0.02),
            "area_total_construccion": round(area, 2),
            "altura_total_construccion": round(pisos * self.rng.uniform(2.5, 3.0), 2),
            **self.geometria(area / pisos),
        }

    def edificaciones(self, p: dict, privada: bool = False) -> None:
        """Construcciones y unidades de un predio que no es unidad de PH."""
        destinacion = p["destinacion_economica"]
        rural = p["zona"] == "00"
        if destinacion.startswith("Lote_") or destinacion == "Uso_Publico":
            if self.rng.random() > 0.08:
                return  # casi ningún lote tiene construcciones
            principal = "Anexo"
        else:
            principal = TIPO_UNIDAD.get(destinacion, "Residencial")
        anio = self.anio()
        letras = iter(string.ascii_uppercase)
        for i in range(1 + min(int(self.rng.poisson(0.8 if rural else 0.3)), 3)):
            tipo = principal if i == 0 else "Anexo"
            pisos = 1 if tipo == "Anexo" else 1 + min(int(self.rng.poisson(0.3 if rural else 0.6)), 4)
            id_c, letra = self.nuevo("construccion"), next(letras)
            unidades = [
                self.unidad(id_c, letra, tipo, self.elegir(USOS[(tipo, False)]), planta, pisos,
                            anio, self.lognormal(AREA_UNIDAD[tipo], 0.45), privada)
                for planta in range(1, pisos + 1)
            ]
            area = sum(u["area_construida"] for u in unidades)
            p["construcciones"].append(self.construccion(id_c, letra, pisos, area))
            p["unidades"].extend(unidades)

    def titulares_al_azar(self) -> dict:
        agrupacion = bool(self.rng.random() < 0.276)
        if agrupacion:
            tipo = self.elegir(AGRUPACIONES)
            n = (2 + int(self.rng.poisson(0.6)) if self.rng.random() > 0.003
                 else int(self.rng.integers(10, 89)))
            juridicas = {"Grupo_Empresarial": n, "Grupo_Mixto": int(self.rng.integers(1, n))}.get(tipo, 0)
            participacion = float(self.rng.dirichlet(np.ones(n)).max())
        else:
            tipo, n, participacion = None, 1, 1.0
            juridicas = int(self.rng.random() < 0.05)
        naturales = n - juridicas
        sin_sexo = int(self.rng.binomial(naturales, 0.01))
        femenino = int(self.rng.binomial(naturales - sin_sexo, 0.5))
        predios_titular = int(self.rng.choice(
            np.arange(1, 10), p=[0.68, 0.15, 0.07, 0.04, 0.025, 0.015, 0.01, 0.006, 0.004]))
        return {
            "es_agrupacion": agrupacion,
            "tipo_agrupacion": tipo,
            "n_titulares": n,
            "n_persona_natural": naturales,
            "n_persona_juridica": juridicas,
            "n_femenino": femenino,
            "n_masculino": naturales - sin_sexo - femenino,
            "n_sexo_sin_determinar": juridicas + sin_sexo,
            "participacion_max": round(participacion, 4),
            "max_predios_mismo_titular": predios_titular,
        }

    # --- Predios ----------------------------------------------------------------------

    def nombre(self, p: dict) -> str:
        condicion, destino = p["condicion_predio"], p["destinacion_economica"]
        numero = int(p["unidad"]) or int(p["numero_terreno"])
        if condicion == "Via":
            return "Vía"
        if condicion == "Bien_Uso_Publico":
            return str(self.rng.choice(["Parque", "Zona verde", "Escuela", "Polideportivo"]))
        if condicion.startswith("Parque_Cementerio"):
            return "Parque cementerio" if condicion.endswith("Matriz") else f"Bóveda {numero}"
        if condicion.endswith("Matriz"):
            return f"{'Edificio' if condicion.startswith('PH') else 'Condominio'} {numero}"
        if destino.startswith("Lote_"):
            return f"Lote {numero}"
        if condicion == "PH.Unidad_Predial":
            return f"{'Apartamento' if destino == 'Habitacional' else 'Local'} {numero}"
        if destino == "Habitacional":
            return f"Casa {numero}"
        if destino == "Comercial":
            return f"Local {numero}"
        return f"Finca {numero}" if p["zona"] == "00" else f"Predio {numero}"

    def predio(self, condicion: str, zona: str, manzana: str, terreno: str, codigo: str,
               edificio: str = "00", piso: str = "00", unidad: str = "0000") -> dict:
        """Un predio con los campos comunes; cada tipo completa el resto."""
        rng = self.rng
        p = dict.fromkeys(CAMPOS)
        id_predio = self.nuevo("predio")

        if condicion == "Via":
            tipo = "Predio.Publico.Uso_Publico"
        elif condicion == "Bien_Uso_Publico":
            tipo = self.elegir({"Predio.Publico.Uso_Publico": 75, "Predio.Publico.Publico": 25})
        elif condicion == "NPH" and rng.random() < 0.015:
            tipo = self.elegir({"Predio.Publico.Publico": 2, "Predio.Publico.Baldio": 1})
        else:
            tipo = "Predio.Privado"

        resultado = self.elegir(RESULTADOS_VISITA)
        if resultado == "Exitoso":
            contactos = 1 + int(rng.binomial(3, 0.15))
        elif resultado in ("Incompleto", "Menor_Edad"):
            contactos = int(rng.binomial(1, 0.5))
        else:
            contactos = 0

        informal = condicion == "Informal"
        fuente = (self.elegir({"Sin_Documento": 80, "Documento_Privado": 20}) if informal
                  else self.elegir(FUENTES))
        tenencia = FECHA_SIN_DATO if rng.random() < 0.034 else self.fecha(date(1960, 1, 1),
                                                                          date(2025, 12, 31))
        sin_matricula = informal or condicion == "Via" or (
            rng.random() < (0.7 if condicion == "Bien_Uso_Publico" else 0.06))

        p.update({
            "id_predio": id_predio,
            "departamento": DEPARTAMENTO,
            "municipio": MUNICIPIO,
            "numero_predial": (DEPARTAMENTO + MUNICIPIO + zona + "000000" + manzana + terreno
                               + codigo + edificio + piso + unidad),
            "zona": zona,
            "sector": "00",
            "comuna": "00",
            "barrio": "00",
            "manzana_vereda": manzana,
            "numero_terreno": terreno,
            "condicion_propiedad": codigo,
            "edificio": edificio,
            "piso": piso,
            "unidad": unidad,
            "id_operacion": f"OP-{id_predio:05d}",
            "codigo_orip": CODIGO_ORIP,
            "matricula_inmobiliaria": None if sin_matricula else int(rng.integers(10_000, 999_999)),
            "codigo_homologado": "SIM" + "".join(rng.choice(list(string.ascii_uppercase
                                                                  + string.digits), 8)),
            "avaluo_catastral": 0.0,
            "tipo": tipo,
            "condicion_predio": condicion,
            "destinacion_economica": self.elegir(DESTINOS.get((condicion, zona))
                                                 or DESTINOS[(condicion, None)]),
            "area_registral_m2": 0.0,
            "fecha_visita_predial": (FECHA_VISITA_CENTINELA if rng.random() < 0.22
                                     else self.fecha(INICIO_VISITAS, FIN_VISITAS)),
            "resultado_visita": resultado,
            "observaciones": None if rng.random() < 0.85 else str(rng.choice(OBSERVACIONES)),
            "tipo_novedad_numero_predial": None if rng.random() < 0.32 else self.elegir(NOVEDADES),
            "n_contactos_visita": contactos,
            "autoriza_notificaciones": None if contactos == 0 else bool(rng.random() < 0.6),
            "tipo_direccion": "No_Estructurada",
            "es_direccion_principal": True,
            "n_unidades_prediales": 0,
            "ids_predios_informales": [],
            "ids_predios_formales": [],
            "construcciones": [],
            "unidades": [],
            "tipo_derecho": (self.elegir({"Posesion": 60, "Ocupacion": 40}) if informal
                             else self.elegir(DERECHOS)),
            "fraccion_derecho": 1.0 if rng.random() > 0.001 else 0.5,
            "fecha_inicio_tenencia": tenencia,
            "tipo_fuente": fuente,
            "estado_disponibilidad": "Disponible",
            "tipo_principal": None if rng.random() < 0.02 else self.elegir(PRINCIPALES),
            "fecha_documento_fuente": tenencia,
            "ente_emisor": None if fuente == "Sin_Documento" else str(rng.choice(ENTES_EMISORES)),
            "numero_fuente": None if fuente == "Sin_Documento" else str(int(rng.integers(1, 5000))),
            "observacion_fuente": None if rng.random() < 0.9 else "Sin observaciones",
        })
        p["nombre"] = self.nombre(p)
        self.predios.append(p)
        return p

    def avaluo(self, p: dict, factor: float = 1.0, sigma: float = 0.75) -> float:
        grupo = prep.agrupar_destino(p["destinacion_economica"],
                                     "Urbano" if p["zona"] == "01" else "Rural")
        if self.rng.random() < 0.015:
            return 0.0
        return float(round(MEDIANA_AVALUO[grupo] * factor * self.rng.lognormal(0.0, sigma), -3))

    def registral(self, area: float) -> float:
        return 0.0 if self.rng.random() < 0.05 else round(area * self.rng.uniform(0.85, 1.15), 2)

    def nph(self) -> None:
        zona = "01" if self.rng.random() < 0.56 else "00"
        p = self.predio("NPH", zona, *self.ubicacion(zona), CODIGO_CONDICION["NPH"])
        agro = prep.agrupar_destino(p["destinacion_economica"], "Rural") == "Agropecuario"
        area = (self.lognormal(160, 0.7) if zona == "01"
                else self.lognormal(25_000 if agro else 3_000, 1.2))
        p["terreno"] = self.terreno(area)
        self.edificaciones(p)
        p["area_registral_m2"] = self.registral(area)
        p["avaluo_catastral"] = self.avaluo(p)

    def publico(self, condicion: str) -> None:
        zona = "01" if self.rng.random() < 0.7 else "00"
        p = self.predio(condicion, zona, *self.ubicacion(zona), CODIGO_CONDICION[condicion])
        area = self.lognormal(6_000 if condicion == "Via" else 2_500, 0.8)
        p["terreno"] = self.terreno(area)
        if condicion == "Bien_Uso_Publico" and self.rng.random() < 0.2:
            self.edificaciones(p)
        if condicion == "Bien_Uso_Publico" and self.rng.random() < 0.2:
            p["avaluo_catastral"] = float(round(self.lognormal(300e6, 0.8), -3))
        p["area_registral_m2"] = 0.0 if self.rng.random() < 0.7 else round(area, 2)

    def informales(self, cuantos: int) -> None:
        """Mejoras e informales sobre el terreno de un predio NPH privado."""
        formales = [p for p in self.predios
                    if p["condicion_predio"] == "NPH" and p["tipo"] == "Predio.Privado"]
        for _ in range(cuantos):
            formal = formales[int(self.rng.integers(len(formales)))]
            numero = len(formal["ids_predios_informales"]) + 1
            codigo = "5" if self.rng.random() < 0.69 else "2"
            p = self.predio("Informal", formal["zona"], formal["manzana_vereda"],
                            formal["numero_terreno"], codigo, unidad=f"{numero:04d}")
            p["ids_predios_formales"] = [formal["id_predio"]]
            formal["ids_predios_informales"].append(p["id_predio"])
            if self.rng.random() < 0.9:
                self.edificaciones(p)
            p["avaluo_catastral"] = 0.0 if self.rng.random() < 0.25 else self.avaluo(p, 0.4)

    def propiedad_horizontal(self, tipo: str, n_unidades: int) -> None:
        """Una matriz (PH, condominio o parque cementerio) con sus unidades prediales."""
        rng = self.rng
        zona = "01" if tipo != "Condominio" or rng.random() < 0.6 else "00"
        manzana, terreno = self.ubicacion(zona)
        codigo = CODIGO_CONDICION[tipo]
        matriz = self.predio(f"{tipo}.Matriz", zona, manzana, terreno, codigo)
        area_terreno = self.lognormal({"PH": 2_500, "Condominio": 30_000,
                                       "Parque_Cementerio": 40_000}[tipo], 0.7)
        matriz["terreno"] = self.terreno(area_terreno)
        matriz["area_registral_m2"] = self.registral(area_terreno)
        matriz["n_unidades_prediales"] = n_unidades
        anio = self.anio()

        torres = []  # (id_construccion, letra, pisos) de la matriz
        if tipo == "PH":
            for i in range(1 + min(int(rng.poisson(0.6)), 5)):
                pisos = int(np.clip(round(self.lognormal(5, 0.45)), 2, 20))
                torres.append((self.nuevo("construccion"), string.ascii_uppercase[i], pisos))
        elif tipo == "Parque_Cementerio":
            torres.append((self.nuevo("construccion"), "A", 1))

        unidades = []
        area_por_torre: dict[int, float] = defaultdict(float)
        for k in range(1, n_unidades + 1):
            if tipo == "PH":
                indice = int(rng.integers(len(torres)))
                id_c, letra, pisos = torres[indice]
                piso = int(rng.integers(1, pisos + 1))
                u = self.predio("PH.Unidad_Predial", zona, manzana, terreno, codigo,
                                edificio=f"{indice + 1:02d}", piso=f"{piso:02d}", unidad=f"{k:04d}")
                clase = TIPO_UNIDAD.get(u["destinacion_economica"], "Residencial")
                area = self.lognormal(70 if clase == "Residencial" else 55, 0.4)
                u["unidades"].append(self.unidad(id_c, letra, clase, self.elegir(USOS[(clase, True)]),
                                                 piso, 1, anio, area, privada=True))
                if clase == "Residencial" and rng.random() < 0.4:
                    u["unidades"].append(self.unidad(id_c, letra, "Residencial", "Garajes_En_PH", 1, 1,
                                                     anio, self.lognormal(12, 0.2), privada=True,
                                                     tipo_planta="Sotano"))
                privada = sum(x["area_privada_construida"] for x in u["unidades"])
                area_por_torre[id_c] += privada
                u["area_registral_m2"] = self.registral(privada)
                u["avaluo_catastral"] = self.avaluo(u, factor=1.15, sigma=0.55)
            elif tipo == "Condominio":
                u = self.predio("Condominio.Unidad_Predial", zona, manzana, terreno, codigo,
                                unidad=f"{k:04d}")
                self.edificaciones(u, privada=True)
                lote = self.lognormal(300, 0.5)
                if rng.random() < 0.4:
                    u["terreno"] = self.terreno(lote)
                u["area_registral_m2"] = self.registral(lote)
                u["avaluo_catastral"] = self.avaluo(u, factor=1.3)
            else:
                u = self.predio("Parque_Cementerio.Unidad_Predial", zona, manzana, terreno, codigo,
                                unidad=f"{k:04d}")
                u["area_registral_m2"] = round(float(rng.uniform(2.0, 3.0)), 2)
                u["avaluo_catastral"] = float(round(self.lognormal(4e6, 0.4), -3))
                # Las bóvedas son unidades de construcción de la matriz
                id_c, letra, _ = torres[0]
                matriz["unidades"].append(self.unidad(id_c, letra, "Institucional", "Parque_Cementerio",
                                                      1, 1, anio, u["area_registral_m2"], privada=True))
            u["id_predio_matriz"] = matriz["id_predio"]
            unidades.append(u)

        # Coeficiente de copropiedad: la parte de cada unidad en el área privada total
        pesos = np.array([sum(x["area_privada_construida"] or 0.0 for x in u["unidades"])
                          or u["area_registral_m2"] or 1.0 for u in unidades])
        for u, peso in zip(unidades, pesos):
            u["coeficiente_copropiedad"] = round(float(peso / pesos.sum()), 6)

        for id_c, letra, pisos in torres:
            if tipo == "Parque_Cementerio":
                area = sum(x["area_construida"] for x in matriz["unidades"]) or 1.0
            else:
                area = area_por_torre[id_c] * 1.25 or 200.0  # más las áreas comunes
            matriz["construcciones"].append(self.construccion(id_c, letra, pisos, area))
        if tipo == "PH" and rng.random() < 0.5:
            id_c, letra, _ = torres[0]
            matriz["unidades"].append(self.unidad(id_c, letra, "Residencial", "Salon_Comunal", 1, 1,
                                                  anio, self.lognormal(60, 0.3), privada=True))

        if tipo != "Parque_Cementerio" and rng.random() < 0.98:
            privada = float(pesos.sum()) if tipo == "PH" else sum(
                x["area_privada_construida"] or 0.0 for u in unidades for x in u["unidades"])
            parte_privada = rng.uniform(0.5, 0.8)
            matriz["ph_matriz"] = {
                "area_total_terreno": round(area_terreno, 2),
                "area_total_terreno_privada": round(area_terreno * parte_privada, 2),
                "area_total_terreno_comun": round(area_terreno * (1 - parte_privada), 2),
                "area_total_construida": round(privada * 1.25, 2),
                "area_total_construida_privada": round(privada, 2),
                "area_total_construida_comun": round(privada * 0.25, 2),
                "numero_torres": len(torres),
                "total_unidades_privadas": n_unidades,
            }

    # --- Titulares y facturación ------------------------------------------------------

    def asignar_titulares(self) -> None:
        """Dueños grandes (unidades de unos pocos edificios, o el cementerio) y el resto al azar."""
        rng = self.rng
        escala = len(self.predios) / construir.PREDIOS_ESPERADOS
        tamanos: list[int] = []
        for tamano in PREDIOS_DUENOS_GRANDES:
            tamano = max(10, round(tamano * escala))
            if tamanos and tamano >= tamanos[-1]:
                tamano = tamanos[-1] - 1
            if tamano < 10:
                break
            tamanos.append(tamano)

        cementerio = [i for i, p in enumerate(self.predios)
                      if p["condicion_predio"] == "Parque_Cementerio.Unidad_Predial"]
        por_matriz: dict[int, list[int]] = defaultdict(list)
        for i, p in enumerate(self.predios):
            if p["condicion_predio"] in ("PH.Unidad_Predial", "Condominio.Unidad_Predial"):
                por_matriz[p["id_predio_matriz"]].append(i)
        lotes = [i for i, p in enumerate(self.predios)
                 if p["condicion_predio"] == "NPH" and p["destinacion_economica"].startswith("Lote_")]
        matrices = list(por_matriz)
        rng.shuffle(matrices)

        tomados: set[int] = set()
        for j, tamano in enumerate(tamanos):
            if j == 0 and len(cementerio) >= tamano:
                elegidos = [int(i) for i in rng.choice(cementerio, tamano, replace=False)]
            else:
                elegidos = []
                while matrices and len(elegidos) < tamano:
                    libres = [i for i in por_matriz[matrices.pop()] if i not in tomados]
                    parte = max(1, int(len(libres) * rng.uniform(0.3, 0.8)))
                    elegidos.extend(libres[:min(parte, tamano - len(elegidos))])
                libres = [i for i in lotes if i not in tomados]
                elegidos.extend(libres[:tamano - len(elegidos)])
            for i in elegidos:
                tomados.add(i)
                self.dueno_de[i] = f"D{j}"
                self.predios[i]["titulares"] = {
                    "es_agrupacion": False, "tipo_agrupacion": None, "n_titulares": 1,
                    "n_persona_natural": 0, "n_persona_juridica": 1, "n_femenino": 0,
                    "n_masculino": 0, "n_sexo_sin_determinar": 1, "participacion_max": 1.0,
                    "max_predios_mismo_titular": len(elegidos),
                }
        for p in self.predios:
            if p["titulares"] is None:
                p["titulares"] = self.titulares_al_azar()

    def facturar(self) -> None:
        """IPU facturado de 2026 y pagos de 2025 y 2026, con nulos si el predio no se factura."""
        rng, predios = self.rng, self.predios
        n = len(predios)
        avaluo = np.array([p["avaluo_catastral"] for p in predios])
        grupo = np.array([prep.agrupar_destino(p["destinacion_economica"],
                                               "Urbano" if p["zona"] == "01" else "Rural")
                          for p in predios])
        no_facturado = np.array([NO_FACTURADO[p["condicion_predio"]] for p in predios])
        no_facturado = np.where((avaluo <= 0) & (no_facturado < 1), np.maximum(no_facturado, 0.5),
                                no_facturado)
        facturado = rng.random(n) >= no_facturado

        # Hacienda factura cerca de la mitad del impuesto pleno (comentario de TARIFAS_REFERENCIA_2026)
        ipu = np.round(avaluo * tarifa_referencia(avaluo, grupo) / 1000 * rng.uniform(0.35, 0.75, n), -2)

        log_avaluo = np.log10(np.where(avaluo > 0, avaluo, np.nan))
        z_avaluo = np.nan_to_num((log_avaluo - np.nanmean(log_avaluo)) / np.nanstd(log_avaluo))
        # En orden fijo: el orden de un set de textos cambia en cada proceso de Python, y con
        # él los datos, aunque la semilla sea la misma
        efecto_dueno = {d: rng.normal(0, 1.0) for d in sorted(set(self.dueno_de.values()))}
        matrices = {p["id_predio_matriz"] for p in predios if p["id_predio_matriz"] is not None}
        efecto_edificio = {m: rng.normal(0, 0.6) for m in sorted(matrices)}
        propension = (
            0.35 * z_avaluo
            + 0.45 * np.array([p["resultado_visita"] == "Exitoso" for p in predios])
            + 0.30 * np.array([p["autoriza_notificaciones"] is True for p in predios])
            + 0.25 * np.array([p["titulares"]["n_persona_juridica"] > 0 for p in predios])
            - 0.35 * np.array([p["zona"] == "00" for p in predios])
            - 0.80 * (avaluo <= 0)
            + np.array([efecto_dueno.get(self.dueno_de.get(i), 0.0) for i in range(n)])
            + np.array([efecto_edificio.get(p["id_predio_matriz"], 0.0) for p in predios])
            + rng.normal(0, 0.4, n)
        )

        # Los predios nuevos o desenglobados casi nunca tienen vigencia 2025
        nuevo = np.array([p["tipo_novedad_numero_predial"] in ("Predio_Nuevo", "Desenglobe")
                          for p in predios])
        con_2025 = facturado & (rng.random(n) >= np.where(nuevo, 0.85, 0.07))
        pago_2025 = rng.random(n) < sigmoide(calibrar(propension[con_2025], TASA_PAGO_2025) + propension)
        x_2026 = propension + np.where(con_2025, np.where(pago_2025, 1.9, -1.3), 0.0) + rng.normal(0, 0.3, n)
        pago_2026 = rng.random(n) < sigmoide(calibrar(x_2026[facturado], TASA_PAGO_2026) + x_2026)

        for i, p in enumerate(predios):
            facturada = bool(facturado[i])
            p["ipu_facturado_2026"] = float(ipu[i]) if facturada and avaluo[i] > 0 else None
            p["pago_2026"] = bool(pago_2026[i]) if facturada else None
            p["pago_2025"] = bool(pago_2025[i]) if con_2025[i] else None


def generar(n_predios: int, semilla: int) -> pa.Table:
    g = Generador(semilla)
    cuantos = repartir(PREDIOS_POR_CONDICION, n_predios)
    for tipo in ("PH", "Condominio", "Parque_Cementerio"):
        n_matrices, n_unidades = cuantos[f"{tipo}.Matriz"], cuantos[f"{tipo}.Unidad_Predial"]
        if not n_matrices:
            continue
        # Toda matriz tiene al menos una unidad; el resto se reparte con tamaños desiguales
        base = min(1, n_unidades // n_matrices)
        pesos = g.rng.lognormal(0.0, 1.0, n_matrices)
        reparto = base + g.rng.multinomial(n_unidades - base * n_matrices, pesos / pesos.sum())
        for n_unidades_matriz in reparto:
            g.propiedad_horizontal(tipo, int(n_unidades_matriz))
    for _ in range(cuantos["NPH"]):
        g.nph()
    g.informales(cuantos["Informal"])
    for condicion in ("Bien_Uso_Publico", "Via"):
        for _ in range(cuantos[condicion]):
            g.publico(condicion)
    g.asignar_titulares()
    g.facturar()

    # La misma validación de construir.py: cada fila trae exactamente los campos del esquema,
    # ni uno más ni uno menos
    raiz = pa.struct(construir.CAMPOS_CATASTRO)
    facturacion = [campo for campo, _ in construir.CAMPOS_FACTURACION]
    filas = []
    for i in g.rng.permutation(len(g.predios)):
        p = g.predios[i]
        catastro = {k: v for k, v in p.items() if k not in facturacion}
        fila = construir.ajustar(catastro, raiz, f"predio {p['id_predio']}")
        for campo in facturacion:
            fila[campo] = p[campo]
        filas.append(fila)
    if len({f["numero_predial"] for f in filas}) != len(filas):
        sys.exit("Quedaron números prediales repetidos")
    tabla = pa.Table.from_pylist(filas, schema=construir.ESQUEMA)
    return tabla.replace_schema_metadata({"descripcion": DESCRIPCION})


def main() -> None:
    opciones = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    opciones.add_argument("salida", type=Path, nargs="?", default=SALIDA_POR_DEFECTO,
                          help=f"archivo parquet que se escribe (por defecto {SALIDA_POR_DEFECTO})")
    opciones.add_argument("--predios", type=int, default=construir.PREDIOS_ESPERADOS,
                          help="número de predios (por defecto, los del archivo real)")
    opciones.add_argument("--semilla", type=int, default=SEMILLA)
    argumentos = opciones.parse_args()
    if argumentos.predios < MINIMO_PREDIOS:
        sys.exit(f"Se necesitan al menos {MINIMO_PREDIOS} predios para entrenar el modelo")

    tabla = generar(argumentos.predios, argumentos.semilla)
    salida = argumentos.salida.resolve()
    salida.parent.mkdir(parents=True, exist_ok=True)
    if salida.parent == CARPETA_SINTETICOS and not (CARPETA_SINTETICOS / ".gitignore").exists():
        (CARPETA_SINTETICOS / ".gitignore").write_text(
            "# Datos sintéticos y modelos entrenados con ellos: se generan, no se versionan\n*\n",
            encoding="utf-8")
    pq.write_table(tabla, salida, compression="zstd")

    esquema_igual = pq.read_schema(salida).equals(construir.ESQUEMA, check_metadata=False)
    preparados = prep.cargar_y_preparar_predios(salida)
    print(f"{salida}: {tabla.num_rows} predios sintéticos, {tabla.num_columns} columnas, "
          f"{salida.stat().st_size / 1e6:.1f} MB")
    print(f"Esquema idéntico al de datos/predios/construir.py: {'sí' if esquema_igual else 'NO'}")
    print(f"Unidad de análisis del producto: {len(preparados)} predios privados facturados, "
          f"pago 2026 en el {preparados[prep.OBJETIVO].mean():.1%}")


if __name__ == "__main__":
    main()
