#!/usr/bin/env python3
"""Genera un QR por cada PDF y video enlazado en una página del sitio.

Uso (desde la raíz de nexora-v4):  python3 generar_qr.py manuales
                                    python3 generar_qr.py talento manuales
Requiere:  pip install "qrcode[pil]"
"""
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote

import qrcode
from PIL import Image, ImageDraw, ImageFont

BASE_URL = "https://nexoraconsultoria746-stack.github.io/Nexoraa/"
RAIZ = Path(__file__).resolve().parent

def archivos_de(pagina):
    """Rutas únicas de docs/ y video/, en el orden en que aparecen."""
    html = (RAIZ / f"{pagina}.html").read_text(encoding="utf-8")
    rutas = re.findall(r'(?:href|src)="((?:docs|video)/[^"?#]+)', html)
    return list(dict.fromkeys(unquote(r) for r in rutas))


def crear_qr(ruta, salida):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=12, border=4)
    qr.add_data(BASE_URL + quote(ruta))
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    # Franja inferior con el nombre del archivo
    nombre = Path(ruta).stem
    tipo = "video" if ruta.startswith("video/") else "pdf"
    lienzo = Image.new("RGB", (img.width, img.height + 60), "white")
    lienzo.paste(img, (0, 0))
    dibujo = ImageDraw.Draw(lienzo)
    tam = 24
    while True:
        try:
            fuente = ImageFont.truetype("DejaVuSans.ttf", tam)
        except OSError:
            fuente = ImageFont.load_default()
            break
        if dibujo.textlength(nombre, font=fuente) <= img.width - 30 or tam <= 10:
            break
        tam -= 1
    dibujo.text((img.width / 2, img.height + 15), nombre, fill="black",
                font=fuente, anchor="mm")

    destino = salida / f"{tipo}-{nombre}.png"
    lienzo.save(destino)
    return destino


def main():
    for pagina in sys.argv[1:] or ["manuales"]:
        salida = RAIZ / "qr" / pagina
        salida.mkdir(parents=True, exist_ok=True)
        rutas = archivos_de(pagina)
        for ruta in rutas:
            aviso = "" if (RAIZ / ruta).is_file() else "   <-- OJO: el archivo no existe todavía"
            print(f"{crear_qr(ruta, salida).name}{aviso}")
        print(f"\n{len(rutas)} códigos QR en {salida}\n")


if __name__ == "__main__":
    main()