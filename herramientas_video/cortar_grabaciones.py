"""Corta la voz grabada por los integrantes en un clip por paso del guion.

Desde la raíz del repositorio:

    uv run python -m herramientas_video.cortar_grabaciones entrega-2/video/video_entrega_2.py \\
        media/grabaciones/video_entrega_2/whatsapp

La carpeta de audios trae los archivos tal como llegaron (WhatsApp, cualquier formato) y un
manifest.json con una lista [{"archivo": ..., "remitente": ...}] en el orden en que se
grabaron. Por cada integrante: normaliza el volumen, une sus audios, los transcribe en local
con marcas de tiempo por palabra (faster-whisper, en un proceso por integrante y en
paralelo), alinea las palabras con el texto de sus pasos del guion y corta un clip por paso.

Los clips y el indice.json (texto del paso -> clip) quedan en --salida, por defecto
media/grabaciones/<video>/, la carpeta que usa VOZ_SERVICIO=grabaciones. El índice se
completa en cada corrida: se puede cortar a un integrante a la vez, y los pasos que todavía
no tienen grabación usan la voz de prototipo (ver voz.ServicioGrabaciones).

Imprime, por paso, qué parte del texto se reconoció en la grabación: un paso con poca
cobertura conviene escucharlo (o volver a grabarlo) antes del video final.
"""

import argparse
import json
import re
import subprocess
import sys
import unicodedata
import wave
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

from .creditos import INTEGRANTES
from .guion import RAIZ, recorrer

FRECUENCIA = 48000
PAUSA_ENTRE_AUDIOS = 0.8  # segundos de silencio al unir los audios de un integrante
COBERTURA_MINIMA = 0.35   # fracción de palabras del paso reconocidas para aceptar el corte

# Transcripción en un entorno aparte (faster-whisper no es dependencia del proyecto)
TRANSCRIBIR = r'''
import json, sys, wave
import numpy as np
from faster_whisper import WhisperModel
wav, salida, hilos = sys.argv[1], sys.argv[2], int(sys.argv[3])
# Se le pasan las muestras ya decodificadas (WAV de 16 kHz): el decodificador de faster-whisper
# depende de una versión de PyAV que no siempre coincide.
with wave.open(wav) as w:
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8",
                 cpu_threads=hilos)
segs, _ = m.transcribe(audio, language="es", beam_size=5, word_timestamps=True, vad_filter=True,
                       condition_on_previous_text=False)
palabras = [{"inicio": w.start, "fin": w.end, "texto": w.word} for s in segs for w in s.words]
json.dump(palabras, open(salida, "w", encoding="utf-8"), ensure_ascii=False)
'''


def normalizar(texto):
    sin_tildes = unicodedata.normalize("NFKD", texto.lower())
    sin_tildes = "".join(c for c in sin_tildes if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", sin_tildes)


def integrante_de(remitente):
    """El integrante cuyo nombre contiene el primer nombre del remitente de WhatsApp."""
    primero = normalizar(remitente)[0]
    for nombre in INTEGRANTES:
        if primero in normalizar(nombre):
            return nombre
    sys.exit(f"No sé a qué integrante corresponde el remitente {remitente!r}")


def leer_wav(ruta):
    with wave.open(str(ruta)) as w:
        return w.readframes(w.getnframes())


def escribir_wav(ruta, datos):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FRECUENCIA)
        w.writeframes(datos)


def preparar_fuente(audios, destino):
    """Une los audios de un integrante en un WAV mono, con el volumen normalizado."""
    partes = []
    for i, audio in enumerate(audios):
        tmp = destino.with_name(f"{destino.stem}_{i}.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio), "-ac", "1",
                        "-ar", str(FRECUENCIA), "-af", "highpass=f=80,loudnorm=I=-18:TP=-1.5:LRA=11",
                        "-c:a", "pcm_s16le", str(tmp)], check=True)
        partes.append(leer_wav(tmp))
        tmp.unlink()
    silencio = b"\x00\x00" * int(FRECUENCIA * PAUSA_ENTRE_AUDIOS)
    escribir_wav(destino, silencio.join(partes))


def transcribir(fuente, hilos):
    salida = fuente.with_suffix(".palabras.json")
    a16 = fuente.with_suffix(".16k.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(fuente), "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", str(a16)], check=True)
    subprocess.run(["uv", "run", "--no-project", "--python", "3.12", "--with", "faster-whisper",
                    "--with", "numpy", "python", "-I", "-c", TRANSCRIBIR, str(a16), str(salida), str(hilos)],
                   check=True, env={**__import__("os").environ, "HF_HUB_OFFLINE": "1"})
    return json.loads(salida.read_text(encoding="utf-8"))


def alinear(pasos, palabras):
    """Por paso: (inicio, fin, cobertura) en la grabación, o None si no se encontró."""
    esperado, de_paso = [], []
    for k, paso in enumerate(pasos):
        tokens = normalizar(paso["nota"])
        esperado += tokens
        de_paso += [k] * len(tokens)
    reconocido, tiempos = [], []
    for p in palabras:
        for token in normalizar(p["texto"]):
            reconocido.append(token)
            tiempos.append((p["inicio"], p["fin"]))
    coincidencias = [[] for _ in pasos]
    matcher = SequenceMatcher(None, esperado, reconocido, autojunk=False)
    for bloque in matcher.get_matching_blocks():
        for d in range(bloque.size):
            coincidencias[de_paso[bloque.a + d]].append(tiempos[bloque.b + d])
    resultado = []
    for k, paso in enumerate(pasos):
        total = len(normalizar(paso["nota"])) or 1
        hallado = coincidencias[k]
        cobertura = len(hallado) / total
        if not hallado or cobertura < COBERTURA_MINIMA:
            resultado.append((None, None, cobertura))
        else:
            resultado.append((min(t[0] for t in hallado), max(t[1] for t in hallado), cobertura))
    return resultado


def main():
    opciones = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    opciones.add_argument("video", help="archivo .py del video, con la escena VideoCompleto")
    opciones.add_argument("audios", help="carpeta con los audios y su manifest.json")
    opciones.add_argument("--salida", help="carpeta de los clips (por defecto media/grabaciones/<video>)")
    args = opciones.parse_args()

    video = Path(args.video).resolve()
    carpeta_audios = Path(args.audios).resolve()
    salida = Path(args.salida).resolve() if args.salida else RAIZ / "media" / "grabaciones" / video.stem
    salida.mkdir(parents=True, exist_ok=True)

    manifiesto = json.loads((carpeta_audios / "manifest.json").read_text(encoding="utf-8"))
    por_integrante = {}
    for entrada in manifiesto:
        por_integrante.setdefault(integrante_de(entrada["remitente"]), []).append(
            carpeta_audios / entrada["archivo"])

    _, recorrido = recorrer(video)
    narrados = [(i, p) for i, p in enumerate(recorrido["pasos"]) if p["nota"]]

    fuentes = {}
    for nombre, audios in por_integrante.items():
        corto = normalizar(nombre)[0]
        fuentes[nombre] = salida / f"fuente_{corto}.wav"
        preparar_fuente(audios, fuentes[nombre])
    hilos = max(2, 8 // max(1, len(fuentes)))
    with ThreadPoolExecutor(len(fuentes) or 1) as grupo:
        transcritas = dict(zip(fuentes, grupo.map(lambda n: transcribir(fuentes[n], hilos), fuentes)))

    indice_ruta = salida / "indice.json"
    indice = json.loads(indice_ruta.read_text(encoding="utf-8")) if indice_ruta.exists() else {}
    for nombre, palabras in transcritas.items():
        mios = [(i, p) for i, p in narrados if p["quien"] == nombre]
        cortes = alinear([p for _, p in mios], palabras)
        datos = leer_wav(fuentes[nombre])
        largo = len(datos) / 2 / FRECUENCIA
        corto = normalizar(nombre)[0]
        print(f"\n{nombre}: {len(mios)} pasos, {largo:.0f} s grabados")
        for k, ((i, paso), (ini, fin, cobertura)) in enumerate(zip(mios, cortes)):
            seccion = (paso["seccion"] or "Portada")[:38]
            if ini is None:
                print(f"  paso {i:3d}  {seccion:38s}  sin grabación (cobertura {cobertura:.0%})")
                continue
            anteriores = [c for c in cortes[:k] if c[0] is not None]
            siguientes = [c for c in cortes[k + 1:] if c[0] is not None]
            desde = ini - 0.15 if not anteriores else max(ini - 0.15, (anteriores[-1][1] + ini) / 2)
            hasta = fin + 0.35 if not siguientes else min(fin + 0.35, (fin + siguientes[0][0]) / 2)
            desde, hasta = max(0.0, desde), min(largo, hasta)
            clip = f"{i:03d}_{corto}.wav"
            a, b = int(desde * FRECUENCIA) * 2, int(hasta * FRECUENCIA) * 2
            escribir_wav(salida / clip, datos[a:b])
            indice[" ".join(paso["nota"].split())] = clip
            aviso = "  <- revisar" if cobertura < 0.8 else ""
            print(f"  paso {i:3d}  {seccion:38s}  {hasta - desde:5.1f} s (guion {paso['duracion']:5.1f} s)"
                  f"  cobertura {cobertura:.0%}{aviso}")
    indice_ruta.write_text(json.dumps(indice, ensure_ascii=False, indent=1), encoding="utf-8")
    con_voz = sum(1 for _, p in narrados if " ".join(p["nota"].split()) in indice)
    print(f"\n{indice_ruta.relative_to(RAIZ)}: {con_voz} de {len(narrados)} pasos con grabación")


if __name__ == "__main__":
    main()
