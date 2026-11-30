"""Monta el video con la voz grabada y la grabación de la aplicación encima del marco.

Desde la raíz del repositorio:

    uv run python -m herramientas_video.montar_video entrega-2/video/video_entrega_2.py --borrador
    uv run python -m herramientas_video.montar_video entrega-2/video/video_entrega_2.py

1. Renderiza la escena VideoCompleto con VOZ_SERVICIO=grabaciones: cada paso suena con su
   clip de media/grabaciones/<video>/ (ver cortar_grabaciones.py) y, si todavía no lo tiene,
   con la voz de prototipo en caché o en silencio. Así se puede montar por partes: cada vez
   que llegan grabaciones nuevas se cortan y se vuelve a montar.
2. Toma del mismo render el momento del paso que reserva la grabación de la aplicación
   (EscenaNarrada.grabacion) y pone el video de --demo dentro del marco amarillo, durante
   los segundos reservados.

--borrador renderiza en baja calidad (480p, 15 cps) para revisar rápido; sin él, 1080p a
30 cps. El resultado queda junto al render de manim, con el sufijo _montado.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .guion import RAIZ

# Marco de la grabación en EscenaNarrada.grabacion: 9,2 unidades de ancho, 16:9, centrado
# 0,1 unidades por encima del centro. La pantalla mide 14,2 x 8 unidades.
ANCHO_PANTALLA, ANCHO_MARCO, ALTURA_CENTRO = 128 / 9, 9.2, 0.1


def main():
    opciones = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    opciones.add_argument("video", help="archivo .py del video, con la escena VideoCompleto")
    opciones.add_argument("--borrador", action="store_true", help="baja calidad, para revisar")
    opciones.add_argument("--demo", default="media/demo-aplicacion/demo-aplicacion.mp4",
                          help="grabación de la aplicación que va dentro del marco")
    opciones.add_argument("--grabaciones", help="carpeta con indice.json (por defecto media/grabaciones/<video>)")
    args = opciones.parse_args()

    video = Path(args.video).resolve()
    grabaciones = Path(args.grabaciones).resolve() if args.grabaciones else RAIZ / "media" / "grabaciones" / video.stem
    demo = (RAIZ / args.demo).resolve()
    capturas = RAIZ / "media" / "diapositivas" / f"{video.stem}_montaje"
    shutil.rmtree(capturas, ignore_errors=True)
    calidad = ["-ql"] if args.borrador else ["-qh", "--fps", "30"]
    carpeta_render = "480p15" if args.borrador else "1080p30"

    entorno = dict(os.environ, VOZ_SERVICIO="grabaciones", VOZ_GRABACIONES=str(grabaciones),
                   DIAPOSITIVAS_DIR=str(capturas))
    subprocess.run([sys.executable, "-m", "manim", *calidad, "--progress_bar", "none",
                    str(video), "VideoCompleto"], cwd=RAIZ, env=entorno, check=True)
    render = RAIZ / "media" / "videos" / video.stem / carpeta_render / "VideoCompleto.mp4"
    pasos = json.loads((capturas / "notas.json").read_text(encoding="utf-8"))["pasos"]

    salida = render.with_name(f"{video.stem}_montado.mp4")
    espacio = next((p for p in pasos if p.get("grabacion")), None)
    if espacio is None or not demo.exists():
        print("sin espacio de grabación o sin --demo: se deja el render tal cual")
        shutil.copy(render, salida)
    else:
        ancho, alto = (int(v) for v in subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
             "-of", "csv=p=0", str(render)], capture_output=True, text=True, check=True).stdout.split(","))
        unidad = ancho / ANCHO_PANTALLA
        w = round(ANCHO_MARCO * unidad / 2) * 2
        h = round(w * 9 / 16 / 2) * 2
        x = round(ancho / 2 - w / 2)
        y = round(alto / 2 - ALTURA_CENTRO * unidad - h / 2)
        inicio, segundos = espacio["inicio"], espacio["grabacion"]["segundos"]
        filtro = (f"[1:v]scale={w}:{h},setpts=PTS-STARTPTS+{inicio}/TB[d];"
                  f"[0:v][d]overlay={x}:{y}:enable='between(t,{inicio},{inicio + segundos})':eof_action=pass[v]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(render), "-i", str(demo),
                        "-filter_complex", filtro, "-map", "[v]", "-map", "0:a", "-c:v", "libx264",
                        "-crf", "18", "-preset", "medium", "-c:a", "copy", "-movflags", "+faststart",
                        str(salida)], check=True)
        print(f"grabación de la aplicación: {inicio:.1f} s a {inicio + segundos:.1f} s, marco {w}x{h} en ({x}, {y})")

    indice = grabaciones / "indice.json"
    con_voz = set(json.loads(indice.read_text(encoding="utf-8"))) if indice.exists() else set()
    narrados = [p for p in pasos if p["nota"]]
    grabados = sum(1 for p in narrados if " ".join(p["nota"].split()) in con_voz)
    total = max(p["fin"] for p in pasos)
    print(f"{salida.relative_to(RAIZ)}: {total // 60:.0f}:{total % 60:04.1f}, "
          f"{grabados} de {len(narrados)} pasos con voz grabada")


if __name__ == "__main__":
    main()
