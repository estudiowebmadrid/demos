#!/usr/bin/env python3
"""Genera las demos: una plantilla + un JSON por negocio -> carpeta/index.html.

Uso:
    python3 _sistema/build.py                 # construye todas las fichas de _sistema/datos
    python3 _sistema/build.py datos/x.json    # construye solo esa ficha
La carpeta de salida es el campo "slug" del JSON, en la raiz del repositorio.
"""
import json
import math
import re
import sys
from pathlib import Path
from urllib.parse import quote_plus

from jinja2 import Environment, FileSystemLoader, select_autoescape

SISTEMA = Path(__file__).resolve().parent
RAIZ = SISTEMA.parent

TEMAS = {
    "taller": {
        "foto_hero": "1676018366904-c083ed678e60", "fotos_escenas": ["1670645948617-f06d0d4a92d0", "1616788902258-138db56fe7e5", "1723099971299-3789db53604c"], "objeto_foto": {"id": "1760836395840-fdfebd413333", "escala": 1.16},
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
        "foto_hero": "1585747860715-2ba37e788b70", "fotos_escenas": ["1621605815971-fbc98d665033", "1599351431202-1e0f0137899a", "1605497788044-5a32c7078486"],
        "etiqueta": "Barbería",
        "objeto": "maquinilla", "escenas": [["#1E3B2F", "#FFFFFF"], ["#26292D", "#FFFFFF"], ["#B8893C", "#17251F"]], "particula": "#B8893C",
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
        "foto_hero": "1706353399656-210cca727a33", "fotos_escenas": ["1758691463000-08b98131daf3", "1540205895360-4ad4cffb3aa8", "1519823551278-64ac92734fb1"],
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
        "foto_hero": "1780639026821-f680fae0d99d", "fotos_escenas": ["1590426556824-5d005c1d0ece", "1776191707227-109f5f3f09d3", "1625418277638-6db2d521a78c"],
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
        "foto_hero": "1552627019-947c3789ffb5", "fotos_escenas": ["1564426622559-5af68da63b96", "1565058379802-bbe93b2f703a", "1760877611905-0f885a3ce551"],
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
    "reformas": {
        "etiqueta": "Reformas", "foto_hero": "1786053538161-501fbdd89629", "fotos_escenas": ["1505798577917-a65157d3320a", "1768839725085-829e6ac7ac26", "1769326541248-5e09a8ace25b"],
        "escenas": [["#22313F", "#FFFFFF"], ["#E8B04B", "#1E2224"], ["#D9D4CC", "#1E2224"]], "particula": "#E8B04B",
        "fuentes": "family=Archivo:wdth,wght@62..125,400..800",
        "display": "'Archivo', sans-serif", "texto": "'Archivo', sans-serif",
        "fondo": "#EEECE8", "superficie": "#F7F6F3", "tinta": "#1E2224", "principal": "#22313F", "acento": "#E8B04B", "suave": "#5B6166",
        "radio": "2px", "cta": "Pedir presupuesto por WhatsApp", "titulo_servicios": "Trabajos",
    },
    "estetica": {
        "etiqueta": "Centro de estética", "foto_hero": "1633681926022-84c23e8cb2d6", "fotos_escenas": ["1632345031435-8727f6897d53", "1604654894610-df63bc536371", "1775500835259-d3b3f6d6e2f2"],
        "escenas": [["#3B1F2B", "#FFFFFF"], ["#E8C4C4", "#3B1F2B"], ["#F1EEF3", "#3B1F2B"]], "particula": "#E8C4C4",
        "fuentes": "family=Marcellus&family=Jost:wght@400;500;600",
        "display": "'Marcellus', serif", "texto": "'Jost', sans-serif",
        "fondo": "#F1EEF3", "superficie": "#FAF8FB", "tinta": "#2B1720", "principal": "#3B1F2B", "acento": "#E8C4C4", "suave": "#6E5A64",
        "radio": "999px", "cta": "Pedir cita por WhatsApp", "titulo_servicios": "Tratamientos",
    },
    "gimnasio": {
        "etiqueta": "Gimnasio", "foto_hero": "1689877020200-403d8542d95d", "fotos_escenas": ["1758875570600-8daf8d2f05f3", "1632077804406-188472f1a810", "1771270786606-f5a0e57db762"],
        "escenas": [["#15171A", "#FFFFFF"], ["#2B59FF", "#FFFFFF"], ["#E9EAEC", "#15171A"]], "particula": "#2B59FF",
        "fuentes": "family=Anton&family=Inter+Tight:wght@400;500;700",
        "display": "'Anton', sans-serif", "texto": "'Inter Tight', sans-serif",
        "fondo": "#F2F3F5", "superficie": "#FFFFFF", "tinta": "#15171A", "principal": "#2B59FF", "acento": "#2B59FF", "suave": "#5A6069",
        "radio": "6px", "cta": "Clase de prueba por WhatsApp", "titulo_servicios": "Tarifas",
    },
}


# Ajustes de la plantilla limpia (vitrina con estados, mascara de foto, palabra fantasma)
VITRINA = {
    "taller": ([["#16181B", "#FFFFFF"], ["#1D2126", "#FFFFFF"], ["#16181B", "#FFFFFF"], ["#20252B", "#FFFFFF"]], "circulo", "Taller"),
    "barberia": ([["#121C18", "#FFFFFF"], ["#18261F", "#FFFFFF"], ["#241A15", "#FFFFFF"], ["#121C18", "#FFFFFF"]], "arco", "Barbería"),
    "clinica": ([["#F3F7F7", "#14353A"], ["#E5F0EF", "#14353A"], ["#ECF2F6", "#14353A"], ["#F3F7F7", "#14353A"]], "arco", "Fisio"),
    "restaurante": ([["#F3EDE4", "#2A1E17"], ["#EFE3D1", "#2A1E17"], ["#F1E6D8", "#2A1E17"], ["#F3EDE4", "#2A1E17"]], "arco", "Cocina"),
    "tatuaje": ([["#111013", "#FFFFFF"], ["#191317", "#FFFFFF"], ["#121518", "#FFFFFF"], ["#111013", "#FFFFFF"]], "recto", "Tattoo"),
    "reformas": ([["#F1F0ED", "#1E2224"], ["#E8E5DF", "#1E2224"], ["#ECEAE6", "#1E2224"], ["#F1F0ED", "#1E2224"]], "recto", "Reforma"),
    "estetica": ([["#F7F0F0", "#3B1F2B"], ["#F1E3E5", "#3B1F2B"], ["#F4ECEF", "#3B1F2B"], ["#F7F0F0", "#3B1F2B"]], "arco", "Belleza"),
    "gimnasio": ([["#111215", "#FFFFFF"], ["#171A21", "#FFFFFF"], ["#111215", "#FFFFFF"], ["#191C23", "#FFFFFF"]], "recto", "Train"),
}
OBJETOS_PNG = {"barberia": "maquinilla.png", "tatuaje": "maquina.png", "restaurante": "paellera.png", "reformas": "taladro.png", "gimnasio": "pesa.png", "estetica": "esmalte.png"}
for _k, _png in OBJETOS_PNG.items():
    TEMAS[_k]["objeto_png"] = _png
for _k, (_v, _m, _f) in VITRINA.items():
    TEMAS[_k].update({"vitrina": _v, "mascara": _m, "fantasma": _f})

# Sectores tradicionales sin objeto recortado: portada en dos columnas con las fotos reales del negocio.
# "oficio": carpinteria, cerrajeria, tapiceria, cristaleria, toldos, fontaneria, electricidad, imprenta...
# "comercio": floristeria, panaderia, pasteleria, carniceria, zapateria, ferreteria, merceria, optica...
import copy as _copy
TEMAS["oficio"] = _copy.deepcopy(TEMAS["reformas"])
TEMAS["oficio"].update({"etiqueta": "Oficio", "fantasma": "Oficio", "titulo_servicios": "Lo que hacemos",
    "foto_hero": "1590880795696-20c7dfadacde", "fotos_escenas": ["1683115097279-415af7be0209", "1678184096514-d28596346091", "1683115100702-af818681184d"]})
TEMAS["oficio"].pop("objeto_png", None)
TEMAS["oficio"]["modo"] = "plano"
TEMAS["reformas"]["modo"] = "plano"
TEMAS["comercio"] = _copy.deepcopy(TEMAS["restaurante"])
TEMAS["comercio"].update({"etiqueta": "Comercio", "fantasma": "Tienda", "cta": "Preguntar por WhatsApp", "titulo_servicios": "Lo que encontrarás",
    "foto_hero": "1558861122-40aa75d3a841", "fotos_escenas": ["1639696194673-67b86204b885", "1565695951564-007d8f297e48", "1564046710162-5959a502ffe6"]})
TEMAS["comercio"].pop("objeto_png", None)
TEMAS["comercio"].pop("objeto_foto", None)
TEMAS["comercio"]["modo"] = "producto"


# ---------- Plantilla v2 (estilo Rilova): paletas, objeto 3D y textos por tipo ----------
import colorsys, hashlib

def _hx(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def _mix(a, b, t):
    A, Bc = _hx(a), _hx(b); return "#%02X%02X%02X" % tuple(round(A[i] + (Bc[i] - A[i]) * t) for i in range(3))
def _rgb(h): return ",".join(str(x) for x in _hx(h))
def _lum(h):
    r, g, b = (x / 255 for x in _hx(h)); return .2126 * r + .7152 * g + .0722 * b

PALETAS = {
    "rojo": ("#120B0C", "#FF3131", "#FFB199", "#5A1214"),
    "azul": ("#0A0F1A", "#3D7BFF", "#9CC1FF", "#14305E"),
    "ambar": ("#120E09", "#F2A33A", "#F7D79B", "#5A3A12"),
    "verde": ("#09120D", "#3DDC84", "#B6F2CF", "#124A2C"),
    "rosa": ("#140A10", "#FF5C93", "#FFC2D6", "#5A1634"),
    "violeta": ("#0F0B16", "#9B6BFF", "#D6C4FF", "#36206A"),
    "amarillo": ("#0F0F0B", "#FFD23F", "#FFF0A8", "#4F4310"),
    "turquesa": ("#081212", "#2EC4B6", "#A8EDE6", "#0F4744"),
    "coral": ("#140C0A", "#FF7A59", "#FFC9B8", "#5A2416"),
    "naranja": ("#120C08", "#FF8A1F", "#FFD0A0", "#5A2E0A"),
    "oro": ("#0E0D0A", "#D9B46A", "#F1DFB2", "#4A3A18"),
}

def paleta(nombre):
    bg, acc, acc2, glow = PALETAS[nombre]
    fg = _mix("#F7F3EE", acc, .05); paper = _mix("#F6F2EC", acc, .05); deep = _mix(bg, "#000000", .35)
    accdark = acc if _lum(acc) < .45 else _mix(acc, "#000000", .38)
    return {"bg": bg, "bg2": _mix(bg, "#FFFFFF", .04), "bg3": _mix(bg, "#FFFFFF", .02), "deep": deep, "fg": fg,
            "mut": _mix(fg, bg, .38), "acc": acc, "acc2": acc2, "onacc": "#111111" if _lum(acc) > .55 else "#FFFFFF",
            "paper": paper, "ink": bg, "mut2": _mix(bg, paper, .45), "glow": glow, "soft": _mix(fg, bg, .14), "accdark": accdark,
            "fgrgb": _rgb(fg), "deeprgb": _rgb(deep), "inkrgb": _rgb(bg)}

# (palabras clave en especialidad/nombre, objeto 3D, paletas posibles). Gana la primera que encaje.
OBJETOS = [
    (("neumát",), "neumatico", ["amarillo", "azul"]),
    (("tapicería de coche", "tapiceria de coche", "camper"), "volante", ["azul", "rojo", "naranja"]),
    (("tapicer",), "sillon", ["oro", "coral", "violeta"]),
    (("calzado", "zapat"), "suela", ["ambar", "naranja"]),
    (("mudanza", "porte"), "caja", ["verde", "naranja"]),
    (("armario", "montaje", "mueble"), "armario", ["oro", "ambar"]),
    (("carpinter", "ebanist", "madera"), "madera", ["ambar", "verde"]),
    (("florist", "floral", "vivero"), "flor", ["rosa", "violeta", "coral"]),
    (("ferreter", "cerrajer", "tornill"), "tornillo", ["amarillo", "naranja"]),
    (("telas", "tejid", "mercer"), "rollo", ["coral", "violeta", "turquesa"]),
    (("costura", "arreglos"), "bobina", ["rosa", "coral"]),
]
OBJ_SECTOR = {"taller": ("disco", ["rojo", "naranja", "azul"]), "reformas": ("rodillo", ["naranja", "turquesa", "amarillo"]),
              "oficio": ("tornillo", ["ambar", "azul"]), "comercio": ("bolsa", ["coral", "verde", "oro"]),
              "restaurante": ("cuenco", ["naranja", "oro", "verde"]), "barberia": ("poste", ["oro", "rojo"]),
              "tatuaje": ("gota", ["rojo", "turquesa", "violeta"]), "estetica": ("esmalte", ["rosa", "violeta", "coral"]),
              "gimnasio": ("pesa", ["azul", "amarillo"]), "clinica": ("orbes", ["turquesa", "azul"])}

TIPO = {"taller": "cita", "reformas": "obra", "oficio": "obra", "comercio": "tienda", "restaurante": "mesa",
        "barberia": "persona", "tatuaje": "persona", "estetica": "persona", "gimnasio": "persona", "clinica": "persona"}
PASOS = {
    "cita": (("Claro", "y sin sorpresas"), "Cuatro pasos y ni una sorpresa en la factura.",
             [("Nos escribes", "Por WhatsApp o por teléfono, cuando te venga bien."), ("Revisamos", "Miramos el coche y te decimos qué necesita de verdad."),
              ("Presupuesto", "Sabes el precio antes de empezar."), ("Entrega", "Te avisamos en cuanto está listo.")]),
    "obra": (("Hecho", "a tu medida"), "Del primer mensaje al trabajo terminado, sin líos.",
             [("Nos cuentas", "Por WhatsApp, con una foto si quieres, nos dices qué necesitas."), ("Lo vemos", "Valoramos el trabajo y te aconsejamos la mejor opción."),
              ("Presupuesto", "Sabes el precio y el plazo antes de empezar."), ("Manos a la obra", "Hacemos el trabajo con cuidado y te lo dejamos listo.")]),
    "tienda": (("Trato", "de los de siempre"), "Como en las tiendas de toda la vida, pero también por WhatsApp.",
               [("Pásate o escríbenos", "En la tienda o por WhatsApp, como te venga mejor."), ("Te asesoramos", "Te ayudamos a elegir lo que necesitas."),
                ("Lo preparamos", "Si es un encargo, lo dejamos listo para cuando quieras."), ("Te lo llevas", "Recoges en la tienda sin esperas.")]),
    "mesa": (("Mesa", "sin complicaciones"), "Reservar es tan fácil como mandar un mensaje.",
             [("Reservas", "Por WhatsApp o por teléfono."), ("Te esperamos", "Tu mesa lista a la hora que nos digas."),
              ("Comes a gusto", "Cocina de verdad, sin prisas."), ("Vuelves", "Eso dicen las opiniones.")]),
    "persona": (("A tu", "manera"), "Te escuchamos antes de empezar.",
                [("Pides cita", "Por WhatsApp o por teléfono."), ("Te asesoramos", "Hablamos de lo que quieres antes de empezar."),
                 ("Manos a la obra", "Con calma y cuidando el detalle."), ("Sales contento", "Y si no, nos lo dices.")]),
}
FORM = {"cita": (("Pide tu", "cita"), "Cuéntanos qué necesita el coche y te contestamos por WhatsApp con hueco y presupuesto.", "Servicio", "Marca, modelo y qué le pasa..."),
        "obra": (("Pide", "presupuesto"), "Cuéntanos qué necesitas y te contestamos por WhatsApp con precio y plazo.", "Qué necesitas", "Medidas, fotos que nos puedas mandar, cuándo lo necesitas..."),
        "tienda": (("Haz tu", "encargo"), "Escríbenos qué buscas y te decimos si lo tenemos o te lo preparamos.", "Qué buscas", "Qué necesitas y para cuándo..."),
        "mesa": (("Reserva", "mesa"), "Dinos día, hora y cuántos sois y te confirmamos por WhatsApp.", "Motivo", "Día, hora y número de personas..."),
        "persona": (("Pide tu", "cita"), "Dinos qué quieres y cuándo te viene bien y te confirmamos por WhatsApp.", "Servicio", "Qué quieres y qué días te vienen bien...")}
VERBO = {"cita": "pido cita", "obra": "pido presupuesto", "tienda": "hago un encargo", "mesa": "reservo", "persona": "pido cita"}


def extras_v2(datos, tema):
    clave = ((datos.get("especialidad") or "") + " " + datos.get("nombre", "")).lower()
    obj, pals = OBJ_SECTOR.get(datos["sector"], ("bolsa", ["coral"]))
    for kws, o, ps in OBJETOS:
        if any(k in clave for k in kws):
            obj, pals = o, ps
            break
    obj = datos.get("objeto3d") or obj
    h = int(hashlib.md5(datos["slug"].encode()).hexdigest(), 16)
    pal = paleta(datos.get("paleta") or pals[h % len(pals)])
    tipo = TIPO.get(datos["sector"], "obra")
    pt, pl, pasos = PASOS[tipo]
    ft, flead, fcampo, fph = FORM[tipo]
    horas = "; ".join(f"{x['dia']}: {x['horas']}" for x in datos.get("horario", []))
    servs = ", ".join(s["nombre"].lower() for s in datos.get("servicios", []))
    faq = [("¿Dónde estáis?", datos["direccion"] + "."), ("¿Qué horario tenéis?", horas + "."),
           ("¿Qué hacéis?", servs[:1].upper() + servs[1:] + "."),
           (f"¿Cómo {VERBO[tipo]}?", f"Por WhatsApp o llamando al {datos['telefono']}, o con el formulario de esta página.")]
    partes = (datos.get("titular") or datos["nombre"]).split("|")
    genericas = ("tapicería", "floristería", "carpintería", "ferretería", "neumáticos", "calzado", "talleres", "taller", "reformas", "barbería", "tejidos", "cerrajería")
    huge = partes[1] if len(partes) > 1 and partes[0].lower() in genericas else partes[0]
    return {"pal": pal, "objeto": obj, "pasos_titulo": pt, "pasos_lead": pl, "pasos": pasos, "form_titulo": ft, "form_lead": flead,
            "form_campo": fcampo, "form_placeholder": fph, "faq": faq, "huge": huge, "huge_vw": round(min(13, 120 / max(len(huge), 4)), 1)}


def url_foto(f: str, w: int, h: int, q: int) -> str:
    """Admite: id de Unsplash, URL de Google (googleusercontent) o ruta local relativa a la demo."""
    f = str(f)
    if "googleusercontent.com" in f:
        base = re.sub(r"=[^/=]*$", "", f) if re.search(r"=[whsk][^/]*$", f) else f
        return f"{base}=w{w}-h{h}-c-k-no"
    if f.startswith("http") or f.startswith("/") or "/" in f or f.endswith((".jpg", ".jpeg", ".png", ".webp")):
        return f
    return f"https://images.unsplash.com/photo-{f}?auto=format&fit=crop&w={w}&h={h}&q={q}"


def solo_digitos(tel: str) -> str:
    return "".join(c for c in tel if c.isdigit())


def construir(ruta_json: Path, env: Environment) -> Path:
    datos = json.loads(ruta_json.read_text(encoding="utf-8"))
    tema = dict(TEMAS[datos["sector"]])
    for _k in ("etiqueta", "fantasma", "cta", "titulo_servicios"):
        if datos.get(_k):
            tema[_k] = datos[_k]
    wa = solo_digitos(datos.get("whatsapp") or "")
    if wa and not wa.startswith("34"):
        wa = "34" + wa
    contexto = {
        **datos,
        "tema": tema,
        "wa_link": f"https://wa.me/{wa}?text=" + quote_plus(f"Hola, os escribo desde la web de {datos['nombre']}") if wa else None,
        "mapa": "https://www.google.com/maps?q=" + quote_plus(datos["direccion"]) + "&output=embed",
        "wa_num": wa,
        **extras_v2(datos, tema),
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
    env.filters["foto"] = url_foto
    rutas = [Path(a) if Path(a).is_absolute() else SISTEMA / a for a in sys.argv[1:]] or sorted((SISTEMA / "datos").glob("*.json"))
    for r in rutas:
        print("ok", construir(r, env).relative_to(RAIZ))


if __name__ == "__main__":
    main()
