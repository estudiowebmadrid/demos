#!/usr/bin/env python3
"""Genera las demos: una plantilla + un JSON por negocio -> carpeta/index.html.

Uso:
    python3 _sistema/build.py                 # construye todas las fichas de _sistema/datos
    python3 _sistema/build.py datos/x.json    # construye solo esa ficha
La carpeta de salida es el campo "slug" del JSON, en la raiz del repositorio.
"""
import json
import math
import sys
from pathlib import Path
from urllib.parse import quote_plus

from jinja2 import Environment, FileSystemLoader, select_autoescape

SISTEMA = Path(__file__).resolve().parent
RAIZ = SISTEMA.parent

TEMAS = {
    "taller": {
        "etiqueta": "Taller mecánico",
        "objeto": "rueda", "escenas": [["#1F3A5F", "#FFFFFF"], ["#F2C230", "#1E2328"], ["#1E2328", "#FFFFFF"]], "particula": "#F2C230",
        "fuentes": "family=Barlow+Condensed:wght@500;700;800&family=Barlow:wght@400;500;600",
        "display": "'Barlow Condensed', sans-serif",
        "texto": "'Barlow', sans-serif",
        "fondo": "#E7E5E0",      # hormigon claro
        "superficie": "#F4F3F0",
        "tinta": "#1E2328",      # grafito
        "principal": "#1F3A5F",  # azul mono de trabajo
        "acento": "#F2C230",     # amarillo senalizacion
        "suave": "#5C6670",
        "radio": "4px",
        "cta": "Pedir cita por WhatsApp",
        "titulo_servicios": "Lo que hacemos en el taller",
    },
    "barberia": {
        "etiqueta": "Barbería",
        "objeto": "tijeras", "escenas": [["#1E3B2F", "#FFFFFF"], ["#A3302A", "#FFFFFF"], ["#B8893C", "#17251F"]], "particula": "#B8893C",
        "fuentes": "family=Zilla+Slab:wght@500;700&family=Work+Sans:wght@400;500;600",
        "display": "'Zilla Slab', serif",
        "texto": "'Work Sans', sans-serif",
        "fondo": "#E9EDEA",      # azulejo verde palido
        "superficie": "#F6F8F6",
        "tinta": "#17251F",
        "principal": "#1E3B2F",  # verde botella
        "acento": "#B8893C",     # laton
        "rojo": "#A3302A",
        "suave": "#56655D",
        "radio": "2px",
        "cta": "Reservar por WhatsApp",
        "titulo_servicios": "Precios",
    },
    "clinica": {
        "etiqueta": "Clínica",
        "objeto": "orbes", "escenas": [["#0F5257", "#FFFFFF"], ["#8FD3C1", "#14353A"], ["#DCEBF2", "#14353A"]], "particula": "#8FD3C1",
        "fuentes": "family=Manrope:wght@400;500;600;700;800",
        "display": "'Manrope', sans-serif",
        "texto": "'Manrope', sans-serif",
        "fondo": "#F3F8F9",
        "superficie": "#FFFFFF",
        "tinta": "#14353A",
        "principal": "#0F5257",  # verde azulado
        "acento": "#8FD3C1",     # menta
        "suave": "#4F6B6F",
        "radio": "18px",
        "cta": "Pedir cita por WhatsApp",
        "titulo_servicios": "Tratamientos",
    },
    "restaurante": {
        "etiqueta": "Restaurante",
        "objeto": "cuenco", "escenas": [["#5B6B2F", "#FFFFFF"], ["#E0A526", "#2A1E17"], ["#2A1E17", "#FBFAF6"]], "particula": "#E0A526",
        "fuentes": "family=Young+Serif&family=Karla:wght@400;500;700",
        "display": "'Young Serif', serif",
        "texto": "'Karla', sans-serif",
        "fondo": "#FBFAF6",      # mantel blanco
        "superficie": "#FFFFFF",
        "tinta": "#2A1E17",
        "principal": "#5B6B2F",  # oliva
        "acento": "#E0A526",     # azafran
        "pizarra": "#2F3A33",
        "suave": "#6B5D52",
        "radio": "6px",
        "cta": "Reservar mesa por WhatsApp",
        "titulo_servicios": "De la carta",
    },
    "tatuaje": {
        "etiqueta": "Estudio de tatuaje",
        "objeto": "maquina", "escenas": [["#1D1A22", "#FFFFFF"], ["#B3261E", "#FFFFFF"], ["#1F6F78", "#FFFFFF"]], "particula": "#E9E6E1",
        "fuentes": "family=Pirata+One&family=IBM+Plex+Sans:wght@400;500;600",
        "display": "'Pirata One', serif",
        "texto": "'IBM Plex Sans', sans-serif",
        "fondo": "#E9E6E1",      # papel de flash
        "superficie": "#F5F3EF",
        "tinta": "#1D1A22",
        "principal": "#B3261E",  # rojo tradicional
        "acento": "#1F6F78",     # verde azulado tradicional
        "suave": "#5E5866",
        "radio": "0px",
        "cta": "Pedir presupuesto por WhatsApp",
        "titulo_servicios": "Cómo trabajamos",
    },
}


def solo_digitos(tel: str) -> str:
    return "".join(c for c in tel if c.isdigit())


def construir(ruta_json: Path, env: Environment) -> Path:
    datos = json.loads(ruta_json.read_text(encoding="utf-8"))
    tema = TEMAS[datos["sector"]]
    wa = solo_digitos(datos.get("whatsapp") or datos.get("telefono", ""))
    if wa and not wa.startswith("34"):
        wa = "34" + wa
    contexto = {
        **datos,
        "tema": tema,
        "wa_link": f"https://wa.me/{wa}?text=" + quote_plus(f"Hola, os escribo desde la web de {datos['nombre']}") if wa else None,
        "mapa": "https://www.google.com/maps?q=" + quote_plus(datos["direccion"]) + "&output=embed",
        "tel_link": "tel:+" + ("34" + solo_digitos(datos["telefono"]) if not solo_digitos(datos["telefono"]).startswith("34") else solo_digitos(datos["telefono"])),
    }
    html = env.get_template("plantilla.html").render(**contexto)
    salida = RAIZ / datos["slug"] / "index.html"
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(html, encoding="utf-8")
    return salida


def main():
    env = Environment(loader=FileSystemLoader(SISTEMA), autoescape=select_autoescape(["html"]))
    env.filters["cos"] = math.cos
    env.filters["sin"] = math.sin
    rutas = [Path(a) if Path(a).is_absolute() else SISTEMA / a for a in sys.argv[1:]] or sorted((SISTEMA / "datos").glob("*.json"))
    for r in rutas:
        print("ok", construir(r, env).relative_to(RAIZ))


if __name__ == "__main__":
    main()
