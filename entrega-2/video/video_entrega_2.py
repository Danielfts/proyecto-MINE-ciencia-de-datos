"""Video de sustentación de la entrega final (máximo 12 minutos).

Desde la raíz del repositorio:

    VOZ_SERVICIO=silencio uv run manim -ql entrega-2/video/video_entrega_2.py VideoCompleto
    uv run manim -qh --fps 30 entrega-2/video/video_entrega_2.py VideoCompleto

La primera orden hace un borrador mudo; la segunda, el video con la voz de prototipo
(Gemini TTS, configurada en .env). El flujo completo está en herramientas_video/README.md.

Cada `narrar()` es un paso del guion y una diapositiva. El guion que lee cada
integrante (guion.md) se genera a partir de este archivo.

El tiempo se reparte según el peso de cada actividad en la nota de la entrega final:
preparación de datos 20 %, validación 5 %, modelos 20 %, producto 20 %,
retroalimentación de la organización 15 % y conclusiones 15 %.

Las secciones 1 a 7 resumen las de la primera entrega (unos dos minutos y medio): la nota
de la entrega final no las pondera, así que el tiempo va a las secciones 8 a 13. Los
pasos cuyo texto todavía no se puede escribir (los que dependen de las reuniones con la
organización) llevan `simulado=True`: simulan lo que dirá la sección para medir el
tiempo, y salen marcados en pantalla y en el guion.
"""

import importlib.util
import sys
from pathlib import Path

# El repositorio no es un paquete instalable: se agrega su raíz para importar herramientas_video.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from herramientas_video.escena import *  # noqa: E402

AQUI = Path(__file__).parent

# Segundos reservados en la sección 11 para la grabación de la aplicación en el navegador
DURACION_GRABACION = 60


def cargar_video(ruta, nombre):
    """Importa el video de otra entrega como módulo aparte.

    Sus escenas no entran a este módulo, así que manim no las ofrece como escenas de
    este video. Sus actos siguen usando sus propias imágenes y ayudas (AQUI, caja,
    figura...), porque se resuelven en su módulo.
    """
    especificacion = importlib.util.spec_from_file_location(nombre, ruta)
    modulo = importlib.util.module_from_spec(especificacion)
    sys.modules[nombre] = modulo
    especificacion.loader.exec_module(modulo)
    return modulo


primera = cargar_video(AQUI.parent.parent / "entrega-1" / "video" / "video_entrega_1.py",
                       "video_entrega_1")


def heredado(acto):
    """Un acto de la primera entrega, sin cambios, con la marca de heredado en cada paso."""
    def acto_heredado(self):
        self.heredado = True
        try:
            acto(self)
        finally:
            self.heredado = False

    return acto_heredado


class EntregaBase(primera.EntregaBase):
    TITULO = "Entrega final"
    LIMITE_MINUTOS = 12
    # Participan los cuatro, incluido Gabriel, que no estuvo en la primera entrega.
    INTEGRANTES = [DANIEL, NICOLAS, JOUBERT, GABRIEL]

    # Reparto de la voz, para que cada integrante hable cerca de una cuarta parte:
    #   Daniel: portada, 1, 2 y 10 · Joubert: 3 a 7 y el producto en 11
    #   Nicolás: 8 y 9 · Gabriel: el despliegue en 11, 12 y 13

    def portada(self):
        self.firma()
        titulo = Text("Transición predial 2027", font_size=56)
        subtitulo = Text("Entrega final", font_size=34, color=C_AMARILLO)
        VGroup(titulo, subtitulo).arrange(DOWN, buff=0.5)
        self.narrar(
            (
                "Transición predial 2027: un producto de datos para fijar las tarifas del "
                "impuesto predial después de una actualización catastral. Esta es nuestra "
                "entrega final.",
                lambda d: self.paso(
                    d, Write(titulo), FadeIn(subtitulo, shift=UP * 0.2), tope=1.6
                ),
            ),
            quien=DANIEL,
        )
        self.limpiar()

    # Secciones 1 a 7: resumen de la primera entrega.

    def acto_problematica(self):
        self.seccion("1. Problemática y entendimiento del negocio")
        cifras = VGroup(
            primera.cifra("4,1×", "subió el avalúo\nmediano"),
            primera.cifra("50 %", "del impuesto pleno\nse facturó en 2026"),
            primera.cifra("2027", "vencen los límites\nal aumento"),
        ).arrange(RIGHT, buff=1.4, aligned_edge=UP).move_to(UP * 0.4)
        self.narrar(
            (
                "Multiaservi Consultores asesora a un municipio colombiano que acaba de "
                "actualizar su catastro: el avalúo mediano se multiplicó por 4,1. Aun así, en "
                "2026 se facturó solo la mitad del impuesto pleno, y los límites al aumento "
                "vencen en 2027.",
                lambda d: self.paso(
                    d, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cifras], lag_ratio=0.6),
                    tope=2.6,
                ),
            ),
            (
                "El objetivo es comparar escenarios de tarifas que acerquen el impuesto al pleno "
                "sin un choque excesivo para los predios de mayor impuesto.",
                lambda d: self.nota("Dos indicadores opuestos: convergencia al pleno y choque en la cola."),
            ),
            quien=DANIEL,
        )
        self.limpiar()

    def acto_ideacion(self):
        self.seccion("2. Ideación: el producto de datos")
        piezas = primera.igualar(
            primera.caja("Motor de\nescenarios", font_size=26),
            primera.caja("Modelo de\npago", font_size=26),
            primera.caja("API\nREST", font_size=26),
            primera.caja("Aplicación\nweb", font_size=26),
        ).arrange(RIGHT, buff=0.5).move_to(UP * 1.1)
        destino = primera.caja("Escenario congelado", "con sus cifras en palabras simples, para el Concejo",
                               font_size=28, borde=C_AMARILLO).move_to(DOWN * 1.4)
        destino[1][0].set_color(C_AMARILLO)
        enlace = Arrow(piezas.get_bottom(), destino.get_top(), buff=0.2, color=GRIS, stroke_width=3)
        self.narrar(
            (
                "Lo usan los consultores, que hoy arman cada propuesta en hojas de cálculo. "
                "Proponemos cuatro piezas: un motor de escenarios, un modelo de probabilidad de "
                "pago, una API y una aplicación web.",
                lambda d: self.paso(
                    d, LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in piezas], lag_ratio=0.4), tope=2.4
                ),
            ),
            (
                "Al Concejo llega un escenario congelado, con sus cifras explicadas en palabras simples.",
                lambda d: self.paso(d, GrowArrow(enlace), FadeIn(destino, shift=UP * 0.2)),
            ),
            quien=DANIEL,
        )
        self.limpiar()

    def acto_etica(self):
        self.seccion("3. Aspectos éticos y legales")
        reglas = lista(
            "Ley 1581: el archivo no tiene nombres ni documentos",
            "Solo cifras agregadas: ningún predio individual",
            "Topes legales al aumento del impuesto",
        ).move_to(UP * 0.3)
        self.narrar(
            (
                "Los datos catastrales vinculan predios con personas. Por eso el archivo de "
                "análisis no tiene nombres ni documentos, ninguna salida muestra un predio "
                "individual, y el motor respeta los topes legales al aumento del impuesto.",
                lambda d: self.paso(
                    d, LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in reglas], lag_ratio=0.6), tope=2.6
                ),
            ),
            quien=JOUBERT,
        )
        self.limpiar()

    def acto_enfoque(self):
        self.seccion("4. Enfoque analítico")

        def fila(pregunta, detalle, respuesta):
            p = primera.caja(pregunta, detalle, font_size=26)
            r = primera.caja(respuesta, font_size=26, borde=C_AMARILLO)
            r[1][0].set_color(C_AMARILLO)
            VGroup(p, r).arrange(RIGHT, buff=1.2)
            return VGroup(p, r, Arrow(p.get_right(), r.get_left(), buff=0.15, color=GRIS, stroke_width=3))

        motor = fila("¿Qué tarifas y límites?", "acercar el impuesto al pleno\nsin un choque excesivo",
                     "Motor de escenarios")
        modelo = fila("¿Quién pagará?", "clasificación binaria\ncon tres algoritmos", "Modelo de pago")
        filas = VGroup(motor, modelo).arrange(DOWN, buff=0.7).move_to(UP * 0.3)
        self.narrar(
            (
                "Dos preguntas guían el trabajo. La primera, qué tarifas y límites acercan el "
                "impuesto al pleno sin un choque excesivo, la responde el motor de escenarios.",
                lambda d: self.paso(d, FadeIn(motor, shift=UP * 0.2)),
            ),
            (
                "La segunda, qué tan bien se anticipa si un predio pagará, es una clasificación "
                "binaria con tres algoritmos, evaluada con ROC-AUC, pérdida logarítmica y "
                "calibración, frente a la tasa de pago de cada grupo del historial.",
                lambda d: self.paso(d, FadeIn(modelo, shift=UP * 0.2)),
            ),
            quien=JOUBERT,
        )
        self.limpiar()

    def acto_datos(self):
        self.seccion("5. Recolección de datos")
        fuentes = primera.igualar(
            primera.caja("Levantamiento catastral", "modelo LADM-COL", font_size=26),
            primera.caja("Facturación del predial", "vigencias 2025 y 2026", font_size=26),
        ).arrange(DOWN, buff=0.6)
        archivo = primera.cifra("22 220", "predios en un archivo,\nsin datos personales")
        esquema = VGroup(fuentes, archivo).arrange(RIGHT, buff=2.2).move_to(UP * 0.3)
        enlaces = VGroup(*[
            Arrow(f.get_right(), archivo.get_left(), buff=0.2, color=GRIS, stroke_width=3) for f in fuentes
        ])
        self.narrar(
            (
                "Los datos vienen del levantamiento catastral, en el modelo LADM-COL, y de la "
                "facturación del predial de 2025 y 2026. Se unen por número predial en un "
                "archivo de 22 220 predios, sin datos personales.",
                lambda d: self.paso(
                    d, FadeIn(fuentes, shift=UP * 0.2), *[GrowArrow(e) for e in enlaces],
                    FadeIn(archivo, shift=UP * 0.2), tope=2.4,
                ),
            ),
            quien=JOUBERT,
        )
        self.limpiar()

    def acto_entendimiento(self):
        self.seccion("6. Entendimiento de los datos")
        cifras = VGroup(
            primera.cifra("47 %", "del impuesto lo factura\nel 1 % de los predios"),
            primera.cifra("80 %", "pagó 2026 entre quienes\npagaron 2025"),
            primera.cifra("0,3 %", "pagó entre\nquienes no"),
        ).arrange(RIGHT, buff=1.3, aligned_edge=UP).move_to(UP * 0.4)
        self.narrar(
            (
                "Al entender los datos encontramos un avalúo muy asimétrico, que depende sobre "
                "todo del tamaño, y un impuesto muy concentrado: el 1 % de los predios con mayor "
                "impuesto factura casi la mitad del total.",
                lambda d: self.paso(d, FadeIn(cifras[0], shift=UP * 0.2)),
            ),
            (
                "Y el historial de 2025 domina el pago: pagó el 80 % de quienes pagaron y casi "
                "nadie de quienes no. La incertidumbre está en los predios sin registro.",
                lambda d: self.paso(
                    d, LaggedStart(FadeIn(cifras[1], shift=UP * 0.2), FadeIn(cifras[2], shift=UP * 0.2),
                                   lag_ratio=0.5),
                ),
            ),
            (
                "La bitácora de calidad registra 32 problemas, sobre todo valores de relleno, que "
                "pasan a faltantes con un indicador.",
                lambda d: self.nota("Univariado, multivariado y calidad: 32 problemas en la bitácora."),
            ),
            quien=JOUBERT,
        )
        self.limpiar()

    def acto_conclusiones_iniciales(self):
        self.seccion("7. Conclusiones iniciales")
        cobertura = primera.cifra("87 %", "del levantamiento\ntiene facturación")
        sintesis = lista("Los datos alcanzan para las dos preguntas",
                         "El historial de pago sostiene el recaudo esperado",
                         font_size=28)
        ajustar(VGroup(cobertura, sintesis).arrange(RIGHT, buff=0.9), 12.6).move_to(UP * 0.3)
        self.narrar(
            (
                "En síntesis, los datos alcanzan para las dos preguntas: la facturación cubre el "
                "87 % del levantamiento, y el historial de pago es una base sólida para el "
                "recaudo esperado.",
                lambda d: self.paso(
                    d, FadeIn(cobertura, shift=UP * 0.2),
                    LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in sintesis], lag_ratio=0.5), tope=2.4,
                ),
            ),
            quien=JOUBERT,
        )
        self.limpiar()

    def acto_preparacion(self):
        # Lo hizo Nicolás (notebook 08). Peso en la nota: 20 %.
        self.seccion("8. Preparación de datos")

        # Unidad de análisis y variable objetivo
        embudo = VGroup(
            primera.cifra("22 220", "predios del\nlevantamiento"),
            primera.cifra("19 332", "con facturación\n2026"),
            primera.cifra("18 802", "privados facturados:\nla unidad de análisis"),
        ).arrange(RIGHT, buff=1.3, aligned_edge=UP).move_to(UP * 0.9)
        ajustar(embudo, 12.4)
        flechas = VGroup(
            primera.flecha(embudo[0][0], embudo[1][0]),
            primera.flecha(embudo[1][0], embudo[2][0]),
        )
        objetivo = Text(
            "Objetivo: ¿el predio ya había pagado su impuesto de 2026?   Sí: 64,9 %",
            font_size=28, color=C_TEXTO, t2c={"Objetivo:": C_AMARILLO, "64,9 %": C_AMARILLO},
        )
        ajustar(objetivo).move_to(DOWN * 1.6)
        self.narrar(
            (
                "Para preparar los datos partimos de los 22 220 predios del levantamiento. El "
                "modelo usa los 18 802 predios privados que Hacienda facturó en 2026: sin vías, "
                "bienes de uso público ni predios públicos, que suelen estar exentos.",
                lambda d: self.paso(
                    d, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in embudo], lag_ratio=0.5),
                    LaggedStart(*[GrowArrow(f) for f in flechas], lag_ratio=0.5), tope=2.6,
                ),
            ),
            (
                "Lo que predecimos es si cada predio ya había pagado su impuesto de 2026 al corte "
                "de septiembre. El 65 % lo había hecho.",
                lambda d: self.paso(d, FadeIn(objetivo, shift=UP * 0.2)),
            ),
            quien=NICOLAS,
        )

        # Dos tipos de transformación
        fijas = primera.caja(
            "Reglas fijas", "filtros, limpieza y nuevas características\nse aplican antes de partir los datos",
            font_size=30,
        )
        ajustadas = primera.caja(
            "Se ajustan con entrenamiento", "imputación, one-hot y estandarización\ndentro del pipeline del modelo",
            font_size=30, borde=C_AMARILLO,
        )
        ajustadas[1][0].set_color(C_AMARILLO)
        tipos = primera.igualar(fijas, ajustadas).arrange(RIGHT, buff=0.8)
        tipos.scale_to_fit_width(12.4).move_to(UP * 0.3)

        def mostrar_tipos(d):
            self.despejar(d * 0.3, embudo, flechas, objetivo)
            self.paso(d * 0.7, FadeIn(fijas, shift=UP * 0.2))

        self.narrar(
            (
                "Separamos dos tipos de transformación. Las reglas fijas, como pasar a faltante "
                "los valores de relleno o crear características nuevas, no aprenden nada de los "
                "datos y se aplican antes de partirlos.",
                mostrar_tipos,
            ),
            (
                "Lo que sí aprende de los datos, como las medianas para imputar, las categorías "
                "del one-hot o la estandarización, se ajusta solo con entrenamiento, para no "
                "filtrar información de validación ni de prueba.",
                lambda d: self.paso(
                    d, FadeIn(ajustadas, shift=UP * 0.2),
                    nota="Así, validación y prueba son datos que el modelo de verdad no vio.",
                ),
            ),
        )

        # Las características
        total = primera.cifra("25", "características conocidas\nantes del pago")
        grupos = lista(
            "Historial de pago 2025, con «sin registro»",
            "Valor y tamaño, en escala logarítmica",
            "Edificio: pisos y terreno de la matriz en la PH",
            "Dueño: cuántos predios tiene y cómo pagaron los otros",
            font_size=26,
        )
        caracteristicas = VGroup(total, grupos).arrange(RIGHT, buff=0.9).move_to(UP * 0.3)
        ajustar(caracteristicas, 13.0)

        def mostrar_caracteristicas(d):
            self.despejar(d * 0.3, tipos)
            self.paso(d * 0.7, FadeIn(total, shift=UP * 0.2), FadeIn(grupos[0], shift=RIGHT * 0.2))

        self.narrar(
            (
                "Construimos 25 características conocidas antes del pago. La más fuerte es el "
                "historial de 2025, con una categoría propia para los predios sin registro.",
                mostrar_caracteristicas,
            ),
            (
                "Las demás describen el valor y el tamaño del predio, en escala logarítmica; el "
                "edificio, con los pisos y el terreno de la matriz en la propiedad horizontal; y "
                "al dueño: cuántos predios tiene y cómo pagaron sus otros predios el año anterior.",
                lambda d: self.paso(
                    d, LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in grupos[1:]], lag_ratio=0.5),
                    nota="Ya codificadas, son 57 columnas, sin faltantes.", tope=2.4,
                ),
            ),
        )

        # La fuga de información
        fuga = primera.caja(
            "Fuga de información",
            "El impuesto facturado parece cambiar cuando el predio paga.\n"
            "Queda fuera del modelo; solo se usa para el recaudo esperado.",
            font_size=38, borde=C_AMARILLO,
        )
        fuga[1][0].set_color(C_AMARILLO)
        ajustar(fuga, 12.4).move_to(UP * 0.3)

        def mostrar_fuga(d):
            self.despejar(d * 0.3, caracteristicas)
            self.paso(d * 0.7, FadeIn(fuga, shift=UP * 0.2))

        self.narrar(
            (
                "Y un hallazgo que cambió el modelo: el impuesto facturado parecía la mejor "
                "variable, pero en unas pocas tarifas exactas pagaban casi todos o casi nadie.",
                mostrar_fuga,
            ),
            (
                "Todo indica que el valor registrado cambia cuando el predio paga. Usarlo sería "
                "predecir con información posterior al pago, así que quedó fuera del modelo. Solo "
                "lo conservamos para calcular el recaudo esperado.",
                lambda d: self.paso(d, Indicate(fuga[1][0], color=C_AMARILLO)),
            ),
        )
        self.limpiar()

    def acto_validacion(self):
        # Lo hizo Nicolás (notebook 09). Peso en la nota: 5 %.
        self.seccion("9. Estrategia de validación")

        # Partición 70/15/15 por dueño
        ancho = 11.0
        partes = [("Entrenamiento", 0.70), ("Validación", 0.15), ("Prueba", 0.15)]
        barras = VGroup(*[
            Rectangle(width=ancho * p, height=0.9, stroke_color=C_TEXTO, stroke_width=2,
                      fill_color=C_AMARILLO if i == 0 else "#000000", fill_opacity=0.9 if i == 0 else 0)
            for i, (_, p) in enumerate(partes)
        ]).arrange(RIGHT, buff=0).move_to(UP * 1.2)
        rotulos = VGroup(*[
            Text(f"{nombre}\n{round(p * 100)} %", font_size=24, color=C_TEXTO, line_spacing=0.8)
            .next_to(barra, DOWN, buff=0.2)
            for (nombre, p), barra in zip(partes, barras)
        ])
        duenos = Text(
            "Cada dueño grande va entero a un solo subconjunto\n"
            "50 dueños con 10 o más predios; el mayor tiene 769",
            font_size=26, color=C_TEXTO, line_spacing=0.9, t2c={"entero": C_AMARILLO},
        )
        ajustar(duenos).move_to(DOWN * 1.5)
        self.narrar(
            (
                "Para validar, partimos los predios en 70 % para entrenar, 15 % para validar y "
                "15 % para la prueba final.",
                lambda d: self.paso(d, FadeIn(barras), FadeIn(rotulos), tope=1.6),
            ),
            (
                "Pero no al azar: hay dueños con cientos de predios que pagan todos o no paga "
                "ninguno. Si un mismo dueño queda a los dos lados, el modelo acierta por "
                "reconocerlo, no por haber aprendido. Por eso cada dueño grande va entero a un "
                "solo subconjunto.",
                lambda d: self.paso(
                    d, FadeIn(duenos, shift=UP * 0.2),
                    nota="Estratificada por el pago, el historial y la condición del predio.",
                ),
            ),
            quien=NICOLAS,
        )

        # Lo que cambia la partición por dueño. Cada columna es un solo texto de varios
        # renglones, para que las filas queden alineadas aunque cambie la altura de las letras.
        def columna(renglones, color=C_TEXTO):
            return Text("\n".join(renglones), font_size=28, color=color, line_spacing=1.3)

        modelos = columna(["Línea base", "Regresión logística", "Árbol de decisión"])
        al_azar = columna(["0,47", "0,44", "0,43"])
        por_dueno = columna(["0,47", "0,47", "0,47"], color=C_AMARILLO)
        cuerpo = VGroup(modelos, al_azar, por_dueno).arrange(RIGHT, buff=1.4, aligned_edge=UP)
        encabezado = VGroup(*[
            Text(texto, font_size=24, color=GRIS).next_to(col, UP, buff=0.35).align_to(col, LEFT)
            for texto, col in zip(["Log-loss en validación", "al azar", "por dueño"], cuerpo)
        ])
        tabla = VGroup(encabezado, cuerpo).move_to(UP * 0.4)

        def mostrar_tabla(d):
            self.despejar(d * 0.3, barras, rotulos, duenos)
            self.paso(d * 0.7, FadeIn(encabezado),
                      LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in cuerpo], lag_ratio=0.4), tope=2.2)

        self.narrar(
            (
                "Esa decisión cambia la evaluación. Con una partición al azar, la regresión "
                "logística y el árbol parecían mejores que la línea base; con la partición por "
                "dueño, su pérdida logarítmica queda igual a la de la línea base.",
                mostrar_tabla,
            ),
            (
                "Los tres subconjuntos conservan la tasa de pago y la composición del conjunto "
                "original. Con validación elegimos los modelos, y la prueba se usa una sola vez, "
                "al final: así, su cifra es una estimación honesta de lo que el modelo hará con "
                "datos nuevos.",
                lambda d: self.nota(
                    "La partición por dueño mide lo que el modelo hará con dueños que no ha visto."
                ),
            ),
        )
        self.limpiar()

    def acto_modelos(self):
        # Lo hizo Daniel con Nicolás (notebook 10). Peso en la nota: 20 %.
        self.seccion("10. Construcción y evaluación del modelo")
        algoritmos = primera.igualar(
            primera.caja("Regresión logística", "16 conjuntos", font_size=26),
            primera.caja("Árbol de decisión", "36 conjuntos", font_size=26),
            primera.caja("Gradient boosting", "48 conjuntos", font_size=26, borde=C_AMARILLO),
        ).arrange(RIGHT, buff=0.5).move_to(UP * 0.8)
        base = Text("frente a la línea base: la tasa de pago de cada grupo del historial",
                    font_size=24, color=GRIS)
        ajustar(base).next_to(algoritmos, DOWN, buff=0.6)
        self.narrar(
            (
                "Probamos tres algoritmos con distintos hiperparámetros: regresión logística, un "
                "árbol de decisión y gradient boosting, cien conjuntos en total. Los comparamos con "
                "la línea base, la tasa de pago de cada grupo del historial, y elegimos por la "
                "pérdida logarítmica en validación, con una regla fijada antes de ver los resultados.",
                lambda d: self.paso(
                    d, LaggedStart(*[FadeIn(a, shift=UP * 0.2) for a in algoritmos], lag_ratio=0.4),
                    FadeIn(base), tope=2.6,
                ),
            ),
            quien=GABRIEL,
        )

        resultado = VGroup(
            primera.cifra("0,80", "ROC-AUC en prueba\n(línea base: 0,76)"),
            primera.cifra("54 %", "de los que no pagan,\nseñalados (línea base: 39 %)"),
        ).arrange(RIGHT, buff=2.0, aligned_edge=UP).move_to(UP * 0.4)

        def mostrar_resultado(d):
            self.despejar(d * 0.3, algoritmos, base)
            self.paso(d * 0.7, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in resultado], lag_ratio=0.5),
                      tope=2.2)

        self.narrar(
            (
                "El gradient boosting fue el único que superó a la línea base en validación. En "
                "prueba, que usamos una sola vez, ordena mejor el riesgo de no pago: un ROC-AUC de "
                "0,80 frente a 0,76, y encuentra al 54 % de los predios que no pagan, frente al 39 % "
                "de la línea base.",
                mostrar_resultado,
            ),
        )

        curvas = figura(AQUI / "imagenes" / "roc-calibracion-prueba.png", alto=3.9)
        ajustar(curvas, 12.6).move_to(UP * 0.35)

        def mostrar_curvas(d):
            self.despejar(d * 0.3, resultado)
            self.paso(d * 0.7, FadeIn(curvas),
                      nota="Recaudo esperado en prueba: −3,9 % el modelo, −0,9 % la línea base.")

        self.narrar(
            (
                "Pero sus probabilidades no son mejores: su pérdida logarítmica queda igual a la "
                "de la línea base, y su recaudo esperado se queda 3,9 % por debajo de lo pagado, "
                "frente a 0,9 % de la línea base. Por eso proponemos usarlo para priorizar el "
                "cobro, y la tasa por grupo para el recaudo de los escenarios.",
                mostrar_curvas,
            ),
        )

        complejidad = primera.cifra("+0,01", "de mejora en validación\ncon árboles más grandes")
        complejidad.move_to(UP * 0.4)

        def mostrar_complejidad(d):
            self.despejar(d * 0.3, curvas)
            self.paso(d * 0.7, FadeIn(complejidad, shift=UP * 0.2),
                      nota="Más complejidad: más sobreajuste y una evaluación más optimista.")

        self.narrar(
            (
                "¿Y un modelo más complejo? Con árboles más grandes, el gradient boosting mejoraba "
                "apenas una centésima en validación, a cambio de más sobreajuste, y la partición por "
                "dueño ya nos había mostrado cuánto se infla una evaluación optimista. Por eso nos "
                "quedamos con el conjunto elegido.",
                mostrar_complejidad,
            ),
        )

        mejoras = lista(
            "Aprende sobre todo del historial y del dueño",
            "Mejoraría con fechas de pago y cartera",
            "y con un identificador anonimizado del dueño",
            "Validación cruzada por dueño para elegir con menos azar",
            font_size=28,
        ).move_to(UP * 0.4)

        def mostrar_mejoras(d):
            self.despejar(d * 0.3, complejidad)
            self.paso(d * 0.7, LaggedStart(*[FadeIn(m, shift=RIGHT * 0.2) for m in mejoras], lag_ratio=0.4),
                      tope=2.4)

        self.narrar(
            (
                "El modelo aprende sobre todo del historial y del dueño: cuántos predios tiene y "
                "cómo pagaron los demás. Mejoraría con fechas de pago y cartera, con un "
                "identificador anonimizado del dueño y eligiendo los hiperparámetros con "
                "validación cruzada por dueño.",
                mostrar_mejoras,
            ),
        )
        self.limpiar()

    def acto_producto(self):
        # El producto lo construyó Joubert y el despliegue, Gabriel. Peso en la nota: 20 %.
        self.seccion("11. Producto de datos")
        motor = primera.caja("Motor de escenarios", "tarifas y límites por predio", font_size=24)
        modelo = primera.caja("Modelo de pago", "gradient boosting", font_size=24)
        nucleo = primera.igualar(motor, modelo).arrange(DOWN, buff=0.5)
        api = primera.caja("API REST", "FastAPI", font_size=24)
        app = primera.caja("Aplicación web", "Dash, solo cifras agregadas", font_size=24, borde=C_AMARILLO)
        arquitectura = VGroup(nucleo, api, app).arrange(RIGHT, buff=1.2).move_to(UP * 0.3)
        enlaces = VGroup(
            *[Arrow(c.get_right(), api.get_left(), buff=0.15, color=GRIS, stroke_width=3) for c in nucleo],
            Arrow(api.get_right(), app.get_left(), buff=0.15, color=GRIS, stroke_width=3),
        )
        self.narrar(
            (
                "El producto junta cuatro piezas: el motor de escenarios y el modelo de pago, "
                "servidos por una API en FastAPI, y una aplicación web en Dash. Todo lo que "
                "muestra es agregado: ningún predio individual.",
                lambda d: self.paso(
                    d, FadeIn(nucleo, shift=UP * 0.2), *[GrowArrow(e) for e in enlaces],
                    FadeIn(api, shift=UP * 0.2), FadeIn(app, shift=UP * 0.2), tope=2.6,
                ),
            ),
            quien=JOUBERT,
        )

        # Demostración: espacio para una grabación de pantalla de la aplicación en el
        # navegador, con la voz encima. Se graba con los datos sintéticos (variante
        # `sinteticos` de entrega-2/producto/despliegue/) y, al montar el video, reemplaza
        # el marco amarillo durante DURACION_GRABACION segundos (ver guion.md).
        self.play(FadeOut(VGroup(arquitectura, enlaces)), run_time=0.4)
        espacio = self.grabacion(
            DURACION_GRABACION,
            "Recorrido por un escenario en el navegador:\ntarifas, alertas, indicadores, "
            "recaudo esperado y exportación",
            (
                "En la aplicación, el consultor parte de un escenario y ajusta las tarifas por "
                "destino y avalúo, y los límites de crecimiento. Al instante ve las alertas de "
                "legalidad, progresividad y vivienda de menor avalúo, los dos indicadores, el "
                "recaudo esperado y una lectura en palabras simples. Puede comparar escenarios y "
                "exportar el elegido, congelado y con su código de versión, para el Concejo. "
                "También puede probar un predio hipotético para explicar cómo cambiaría su impuesto.",
                None,
            ),
        )

        archivo = primera.caja("modelo.joblib", "cualquier pipeline\nde scikit-learn", font_size=26)
        recargar = primera.caja("Recargar modelo", "sin reiniciar la API", font_size=26, borde=C_AMARILLO)
        cambio = VGroup(archivo, recargar).arrange(RIGHT, buff=1.6).move_to(UP * 0.3)
        cambio.add(Arrow(archivo.get_right(), recargar.get_left(), buff=0.15, color=GRIS, stroke_width=3))

        def mostrar_cambio(d):
            self.despejar(d * 0.3, espacio)
            self.paso(d * 0.7, FadeIn(cambio, shift=UP * 0.2))

        self.narrar(
            (
                "Y el modelo se puede cambiar sin tocar el código: basta reemplazar su archivo y "
                "recargarlo desde la aplicación, que muestra cuál está activo y sus métricas.",
                mostrar_cambio,
            ),
        )

        despliegue = primera.igualar(
            primera.caja("Imagen Docker", "sin datos: se montan\nen solo lectura", font_size=24),
            primera.caja("Datos sintéticos", "para probarlo en\ncualquier equipo", font_size=24),
            primera.caja("Google Cloud Run", "prueba de concepto,\nAPI no expuesta", font_size=24,
                         borde=C_AMARILLO),
        ).arrange(RIGHT, buff=0.6).move_to(UP * 0.3)

        def mostrar_despliegue(d):
            self.despejar(d * 0.3, cambio)
            self.paso(d * 0.7, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in despliegue], lag_ratio=0.4),
                      tope=2.4)

        self.narrar(
            (
                "Para desplegarlo usamos Docker: una imagen sin datos, que los lee en solo "
                "lectura, y otra con datos sintéticos para probarlo en cualquier equipo. Lo "
                "desplegamos en Google Cloud Run como prueba de concepto, con la API oculta detrás "
                "de la aplicación. Cualquier evaluador puede levantarlo con un solo comando de "
                "Docker Compose.",
                mostrar_despliegue,
            ),
            quien=GABRIEL,
        )
        self.limpiar()

    def acto_retroalimentacion(self):
        # Peso en la nota: 15 %. Todo el texto es simulado: depende de las reuniones con
        # Multiaservi (issues #5 y #6) y de la bitácora. Hay que reescribirlo con lo que se
        # acuerde en ellas, con una duración parecida.
        self.seccion("12. Retroalimentación de la organización")
        reuniones = primera.igualar(
            primera.caja("17 de octubre", "alcance y datos", font_size=26),
            primera.caja("28 de noviembre", "avances del modelo\ny del producto", font_size=26),
            primera.caja("29 de noviembre", "presentación final", font_size=26, borde=C_AMARILLO),
        ).arrange(RIGHT, buff=0.9).move_to(UP * 0.6)
        flechas = VGroup(primera.flecha(reuniones[0], reuniones[1]), primera.flecha(reuniones[1], reuniones[2]))
        self.narrar(
            (
                "Durante el semestre tuvimos tres reuniones con Multiaservi. En la primera, el 17 "
                "de octubre, acordamos el alcance: escenarios de tarifas para 2027 y el recaudo "
                "esperado, siempre con cifras agregadas.",
                lambda d: self.paso(d, FadeIn(reuniones[0], shift=UP * 0.2)),
            ),
            (
                "En la segunda revisamos los avances del modelo y del producto, y la consultora "
                "pidió validar el motor con el acuerdo de tarifas vigente y aclarar qué valor "
                "registra la facturación.",
                lambda d: self.paso(d, GrowArrow(flechas[0]), FadeIn(reuniones[1], shift=UP * 0.2)),
            ),
            quien=DANIEL,
            simulado=True,
        )
        self.narrar(
            (
                "Esas conversaciones cambiaron el proyecto: le dimos prioridad a las alertas de "
                "legalidad y de vivienda de menor avalúo, que son las que más pesan en el Concejo, "
                "y a la exportación de un escenario congelado para sustentar la decisión.",
                lambda d: self.paso(d, Indicate(reuniones[1], color=C_AMARILLO)),
            ),
            simulado=True,
        )
        pasos = lista(
            "Comparar escenarios en minutos, no en días",
            "Validar el motor con el IPU 2026",
            "Probar el producto con datos de pago actualizados",
            font_size=28,
        ).move_to(DOWN * 1.5)

        def mostrar_final(d):
            self.paso(d * 0.5, GrowArrow(flechas[1]), FadeIn(reuniones[2], shift=UP * 0.2))
            self.paso(d * 0.5, LaggedStart(*[FadeIn(p, shift=RIGHT * 0.2) for p in pasos], lag_ratio=0.4))

        self.narrar(
            (
                "En la presentación final, la consultora valoró poder comparar escenarios en "
                "minutos y explicar cada tarifa en palabras simples. Como próximos pasos "
                "acordamos validar el motor con el impuesto de 2026 y probar el producto con datos "
                "de pago actualizados antes de llevar una propuesta al Concejo. Cada reunión quedó "
                "registrada en la bitácora de interacciones.",
                mostrar_final,
            ),
            simulado=True,
        )
        self.limpiar()

    def cierre(self):
        # Peso en la nota: 15 %. Los dos primeros pasos ya se pueden decir; el impacto en los
        # KPIs es simulado hasta cuantificarlo con el motor (issue #2).
        self.seccion("13. Conclusiones")
        logros = lista(
            "El producto compara escenarios con los dos indicadores y las alertas",
            "El modelo ordena el riesgo de no pago; el recaudo, la tasa por historial",
            font_size=28,
        ).move_to(UP * 1.0)
        self.narrar(
            (
                "En conclusión, el producto cumple su objetivo: compara escenarios con los dos "
                "indicadores y las alertas, y estima el recaudo esperado. El modelo ordena bien el "
                "riesgo de no pago, aunque para el recaudo basta la tasa de pago por historial.",
                lambda d: self.paso(
                    d, LaggedStart(*[FadeIn(l, shift=RIGHT * 0.2) for l in logros], lag_ratio=0.5), tope=2.2
                ),
            ),
            quien=DANIEL,
        )
        dificultades = lista(
            "Dificultades: la fuga del impuesto y los dueños con cientos de predios",
            "Mejores datos: fechas de pago, cartera e identificador del dueño",
            font_size=28,
        ).next_to(logros, DOWN, buff=0.6, aligned_edge=LEFT)
        self.narrar(
            (
                "Las mayores dificultades fueron la fuga de información en el impuesto facturado "
                "y los dueños con cientos de predios, que nos obligaron a partir los datos por "
                "dueño. Con fechas de pago, cartera y un identificador del dueño, el modelo "
                "mejoraría.",
                lambda d: self.paso(
                    d, LaggedStart(*[FadeIn(l, shift=RIGHT * 0.2) for l in dificultades], lag_ratio=0.5),
                    tope=2.2,
                ),
            ),
        )
        self.narrar(
            (
                "¿Basta el mejor modelo? Para priorizar el cobro aporta: encuentra más predios que "
                "no pagarán que la línea base. Para el recaudo de los escenarios no hace falta, "
                "porque la tasa por historial es más precisa. Lo que más falta no es un "
                "algoritmo mejor, sino mejores datos.",
                lambda d: self.nota("Lo que más falta no es un algoritmo mejor, sino mejores datos."),
            ),
        )
        self.narrar(
            (
                "Con el producto en uso, la consultora podría acercar el impuesto facturado al "
                "pleno en cada vigencia, eligiendo un escenario que mantenga el aumento en la cola "
                "por debajo del umbral que fije la administración, y sustentarlo ante el Concejo "
                "con cifras verificables. Gracias.",
                lambda d: self.nota("Con el producto en uso: más cerca del pleno, con el choque bajo control.",
                                    **{"más cerca del pleno": C_AMARILLO, "con el choque bajo control": C_AMARILLO}),
            ),
            pausa=1.5,
            simulado=True,
        )
        self.limpiar()


# Escenas pequeñas, para probar por partes.


class Portada(EntregaBase):
    def construct(self):
        self.portada()


class Problematica(EntregaBase):
    def construct(self):
        self.acto_problematica()


class Ideacion(EntregaBase):
    def construct(self):
        self.acto_ideacion()


class Etica(EntregaBase):
    def construct(self):
        self.acto_etica()


class Enfoque(EntregaBase):
    def construct(self):
        self.acto_enfoque()


class Datos(EntregaBase):
    def construct(self):
        self.acto_datos()


class Entendimiento(EntregaBase):
    def construct(self):
        self.acto_entendimiento()


class ConclusionesIniciales(EntregaBase):
    def construct(self):
        self.acto_conclusiones_iniciales()


class Preparacion(EntregaBase):
    def construct(self):
        self.acto_preparacion()


class Validacion(EntregaBase):
    def construct(self):
        self.acto_validacion()


class Modelos(EntregaBase):
    def construct(self):
        self.acto_modelos()


class Producto(EntregaBase):
    def construct(self):
        self.acto_producto()


class Retroalimentacion(EntregaBase):
    def construct(self):
        self.acto_retroalimentacion()


class Cierre(EntregaBase):
    def construct(self):
        self.cierre()


class VideoCompleto(EntregaBase):
    def construct(self):
        self.portada()
        self.acto_problematica()
        self.acto_ideacion()
        self.acto_etica()
        self.acto_enfoque()
        self.acto_datos()
        self.acto_entendimiento()
        self.acto_conclusiones_iniciales()
        self.acto_preparacion()
        self.acto_validacion()
        self.acto_modelos()
        self.acto_producto()
        self.acto_retroalimentacion()
        self.cierre()
