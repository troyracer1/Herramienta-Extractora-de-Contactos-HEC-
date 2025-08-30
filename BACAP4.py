import os
import re
import csv
import pdfplumber
import tkinter as tk
from tkinter import filedialog, messagebox
import unicodedata

# --- BASE DE DATOS DE PAÍSES ---
PAISES = [
    {
        "nombre": "Perú",
        "prefijo": "+51",
        "patron_movil": re.compile(r"(?:\+?51|\(?51\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"),
        "patrones_tel": [
            r"(?:\+?51|\(?51\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"
        ],
        "palabras_clave": ["perú", "peru", "lima", "dni", "arequipa", "trujillo", "cusco", "cuzco", "piura", "chiclayo"]
    },
    {
        "nombre": "Chile",
        "prefijo": "+56",
        "patron_movil": re.compile(r"(?:\+?56|\(?56\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"),
        "patrones_tel": [
            r"(?:\+?56|\(?56\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"
        ],
        "palabras_clave": ["chile", "chileno", "chilena", "rut", "santiago", "valparaiso", "valparaíso", "concepcion", "concepción", "antofagasta"]
    },
    {
        "nombre": "Colombia",
        "prefijo": "+57",
        "patron_movil": re.compile(r"(?:\+?57|\(?57\)?)?[\s\-]*3(?:[\s\-]?\d){9}\b"),
        "patrones_tel": [
            r"(?:\+?57|\(?57\)?)?[\s\-]*3(?:[\s\-]?\d){9}\b"
        ],
        "palabras_clave": ["colombia", "colombiano", "colombiana", "cedula", "cédula", "bogota", "bogotá", "medellin", "medellín", "barranquilla", "cali", "cartagena"]
    },
    {
        "nombre": "Bolivia",
        "prefijo": "+591",
        "patron_movil": re.compile(r"(?:\+?591|\(?591\)?)?[\s\-]*7(?:[\s\-]?\d){7}\b"),
        "patrones_tel": [
            r"(?:\+?591|\(?591\)?)?[\s\-]*7(?:[\s\-]?\d){7}\b"
        ],
        "palabras_clave": ["bolivia", "boliviano", "boliviana", "la paz", "santa cruz", "cochabamba", "tarija", "oruro", "potosi", "potosí"]
    },
    {
        "nombre": "Argentina",
        "prefijo": "+54",
        "patron_movil": re.compile(r"(?:\+?54|\(?54\)?)?[\s\-]*9?(?:[\s\-]?\d){10}\b"),
        "patrones_tel": [
            r"(?:\+?54|\(?54\)?)?[\s\-]*9?(?:[\s\-]?\d){10}\b"
        ],
        "palabras_clave": ["argentina", "argentino", "argentina", "buenos aires", "cordoba", "córdoba", "rosario", "mendoza", "la plata"]
    },
    {
        "nombre": "Brasil",
        "prefijo": "+55",
        "patron_movil": re.compile(r"(?:\+?55|\(?55\)?)?[\s\-]*\d{2}[\s\-]*9(?:[\s\-]?\d){8}\b"),
        "patrones_tel": [
            r"(?:\+?55|\(?55\)?)?[\s\-]*\d{2}[\s\-]*9(?:[\s\-]?\d){8}\b"
        ],
        "palabras_clave": ["brasil", "brasileño", "brasileña", "sao paulo", "rio de janeiro", "brasilia", "salvador", "porto alegre"]
    },
    {
        "nombre": "Uruguay",
        "prefijo": "+598",
        "patron_movil": re.compile(r"(?:\+?598|\(?598\)?)?[\s\-]*9(?:[\s\-]?\d){7}\b"),
        "patrones_tel": [
            r"(?:\+?598|\(?598\)?)?[\s\-]*9(?:[\s\-]?\d){7}\b"
        ],
        "palabras_clave": ["uruguay", "uruguayo", "uruguaya", "montevideo", "salto", "paysandu", "paysandú"]
    },
    {
        "nombre": "Paraguay",
        "prefijo": "+595",
        "patron_movil": re.compile(r"(?:\+?595|\(?595\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"),
        "patrones_tel": [
            r"(?:\+?595|\(?595\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"
        ],
        "palabras_clave": ["paraguay", "paraguayo", "paraguaya", "asuncion", "asunción", "ciudad del este", "encarnacion", "encarnación"]
    },
    {
        "nombre": "Ecuador",
        "prefijo": "+593",
        "patron_movil": re.compile(r"(?:\+?593|\(?593\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"),
        "patrones_tel": [
            r"(?:\+?593|\(?593\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"
        ],
        "palabras_clave": ["ecuador", "ecuatoriano", "ecuatoriana", "quito", "guayaquil", "cuenca", "manta", "machala"]
    },
    {
        "nombre": "Venezuela",
        "prefijo": "+58",
        "patron_movil": re.compile(r"(?:\+?58|\(?58\)?)?[\s\-]*4(?:[\s\-]?\d){9}\b"),
        "patrones_tel": [
            r"(?:\+?58|\(?58\)?)?[\s\-]*4(?:[\s\-]?\d){9}\b"
        ],
        "palabras_clave": ["venezuela", "venezolano", "venezolana", "caracas", "maracaibo", "valencia", "barquisimeto", "maracay"]
    },
    {
        "nombre": "Panamá",
        "prefijo": "+507",
        "patron_movil": re.compile(r"(?:\+?507|\(?507\)?)?[\s\-]*6(?:[\s\-]?\d){7}\b"),
        "patrones_tel": [
            r"(?:\+?507|\(?507\)?)?[\s\-]*6(?:[\s\-]?\d){7}\b"
        ],
        "palabras_clave": ["panamá", "panama", "panameño", "panameña", "ciudad de panamá", "colón", "david", "santiago de veraguas"]
    },
    {
        "nombre": "Perú",
        "prefijo": "+51",
        "patron_movil": re.compile(r"(?:\+?51|\(?51\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"),
        "patrones_tel": [
            r"(?:\+?51|\(?51\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b",
            r"(?:\+?51|\(?51\)?)?[\s\-]?\d(?:[\s\-]?\d){5,6}\b"
        ],
        "palabras_clave": ["perú", "peru", "lima", "dni", "arequipa", "trujillo", "cusco", "cuzco", "piura", "chiclayo"]
    },
    {
        "nombre": "Chile",
        "prefijo": "+56",
        "patron_movil": re.compile(r"(?:\+?56|\(?56\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"),
        "patrones_tel": [
            r"(?:\+?56|\(?56\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b",
            r"(?:\+?56|\(?56\)?)?[\s\-]?\d(?:[\s\-]?\d){5,6}\b"
        ],
        "palabras_clave": ["chile", "chileno", "chilena", "rut", "santiago", "valparaiso", "valparaíso", "concepcion", "concepción", "antofagasta"]
    },
    {
        "nombre": "Colombia",
        "prefijo": "+57",
        "patron_movil": re.compile(r"(?:\+?57|\(?57\)?)?[\s\-]*3(?:[\s\-]?\d){9}\b"),
        "patrones_tel": [
            r"(?:\+?57|\(?57\)?)?[\s\-]*3(?:[\s\-]?\d){9}\b",
            r"(?:\+?57|\(?57\)?)?[\s\-]?\d(?:[\s\-]?\d){5,6}\b"
        ],
        "palabras_clave": ["colombia", "colombiano", "colombiana", "cedula", "cédula", "bogota", "bogotá", "medellin", "medellín", "barranquilla", "cali", "cartagena"]
    },
    {
        "nombre": "Bolivia",
        "prefijo": "+591",
        "patron_movil": re.compile(r"(?:\+?591|\(?591\)?)?[\s\-]*7(?:[\s\-]?\d){7}\b"),
        "patrones_tel": [
            r"(?:\+?591|\(?591\)?)?[\s\-]*7(?:[\s\-]?\d){7}\b",
            r"(?:\+?591|\(?591\)?)?[\s\-]?\d(?:[\s\-]?\d){5,6}\b"
        ],
        "palabras_clave": ["bolivia", "boliviano", "boliviana", "la paz", "santa cruz", "cochabamba", "tarija", "oruro", "potosi", "potosí"]
    },
    {
        "nombre": "Argentina",
        "prefijo": "+54",
        "patron_movil": re.compile(r"(?:\+?54|\(?54\)?)?[\s\-]*9?(?:[\s\-]?\d){10}\b"),
        "patrones_tel": [
            r"(?:\+?54|\(?54\)?)?[\s\-]*9?(?:[\s\-]?\d){10}\b"
        ],
        "palabras_clave": ["argentina", "argentino", "argentina", "buenos aires", "cordoba", "córdoba", "rosario", "mendoza", "la plata"]
    },
    {
        "nombre": "Brasil",
        "prefijo": "+55",
        "patron_movil": re.compile(r"(?:\+?55|\(?55\)?)?[\s\-]*\d{2}[\s\-]*9(?:[\s\-]?\d){8}\b"),
        "patrones_tel": [
            r"(?:\+?55|\(?55\)?)?[\s\-]*\d{2}[\s\-]*9(?:[\s\-]?\d){8}\b"
        ],
        "palabras_clave": ["brasil", "brasileño", "brasileña", "sao paulo", "rio de janeiro", "brasilia", "salvador", "porto alegre"]
    },
    {
        "nombre": "Uruguay",
        "prefijo": "+598",
        "patron_movil": re.compile(r"(?:\+?598|\(?598\)?)?[\s\-]*9(?:[\s\-]?\d){7}\b"),
        "patrones_tel": [
            r"(?:\+?598|\(?598\)?)?[\s\-]*9(?:[\s\-]?\d){7}\b"
        ],
        "palabras_clave": ["uruguay", "uruguayo", "uruguaya", "montevideo", "salto", "paysandu", "paysandú"]
    },
    {
        "nombre": "Paraguay",
        "prefijo": "+595",
        "patron_movil": re.compile(r"(?:\+?595|\(?595\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"),
        "patrones_tel": [
            r"(?:\+?595|\(?595\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"
        ],
        "palabras_clave": ["paraguay", "paraguayo", "paraguaya", "asuncion", "asunción", "ciudad del este", "encarnacion", "encarnación"]
    },
    {
        "nombre": "Ecuador",
        "prefijo": "+593",
        "patron_movil": re.compile(r"(?:\+?593|\(?593\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"),
        "patrones_tel": [
            r"(?:\+?593|\(?593\)?)?[\s\-]*9(?:[\s\-]?\d){8}\b"
        ],
        "palabras_clave": ["ecuador", "ecuatoriano", "ecuatoriana", "quito", "guayaquil", "cuenca", "manta", "machala"]
    },
    {
        "nombre": "Venezuela",
        "prefijo": "+58",
        "patron_movil": re.compile(r"(?:\+?58|\(?58\)?)?[\s\-]*4(?:[\s\-]?\d){9}\b"),
        "patrones_tel": [
            r"(?:\+?58|\(?58\)?)?[\s\-]*4(?:[\s\-]?\d){9}\b"
        ],
        "palabras_clave": ["venezuela", "venezolano", "venezolana", "caracas", "maracaibo", "valencia", "barquisimeto", "maracay"]
    },
    {
        "nombre": "Panamá",
        "prefijo": "+507",
        # En Panamá los móviles empiezan por 6 y tienen 8 dígitos
        "patron_movil": re.compile(r"(?:\+?507|\(?507\)?)?[\s\-]*6(?:[\s\-]?\d){7}\b"),
        "patrones_tel": [
            r"(?:\+?507|\(?507\)?)?[\s\-]*6(?:[\s\-]?\d){7}\b"
        ],
        "palabras_clave": ["panamá", "panama", "panameño", "panameña", "ciudad de panamá", "colón", "david", "santiago de veraguas"]
    },
    {
        "nombre": "Perú",
        "prefijo": "+51",
        "patron_movil": re.compile(r"(?:\+51\s?)?9\d{8}\b"),
        "patrones_tel": [r"(?:\+51\s?)?9\d{8}\b", r"(?:\+51\s?)?\d{6,7}\b"],
        "palabras_clave": [
            "perú", "peru", "lima", "dni", "arequipa", "trujillo", "cusco", "cuzco", "piura", "chiclayo"
        ]
    },
    {
        "nombre": "Chile",
        "prefijo": "+56",
        "patron_movil": re.compile(r"(?:\+56\s?)?9\d{8}\b"),
        "patrones_tel": [r"(?:\+56\s?)?9\d{8}\b", r"(?:\+56\s?)?\d{6,7}\b"],
        "palabras_clave": [
            "chile", "chileno", "chilena", "rut", "santiago", "valparaiso", "valparaíso", "concepcion", "concepción", "antofagasta"
        ]
    },
    {
        "nombre": "Colombia",
        "prefijo": "+57",
        "patron_movil": re.compile(r"(?:\+57\s?)?3\d{9}\b"),
        "patrones_tel": [r"(?:\+57\s?)?3\d{9}\b", r"(?:\+57\s?)?\d{6,7}\b"],
        "palabras_clave": [
            "colombia", "colombiano", "colombiana", "cedula", "cédula", "bogota", "bogotá", "medellin", "medellín", "barranquilla", "cali", "cartagena"
        ]
    },
    {
        "nombre": "Bolivia",
        "prefijo": "+591",
        "patron_movil": re.compile(r"(?:\+591\s?)?7\d{7}\b"),
        "patrones_tel": [r"(?:\+591\s?)?7\d{7}\b", r"(?:\+591\s?)?\d{6,7}\b"],
        "palabras_clave": [
            "bolivia", "boliviano", "boliviana", "la paz", "santa cruz", "cochabamba", "tarija", "oruro", "potosi", "potosí"
        ]
    }
]
# Validación estricta por país: (longitud_total_dígitos, dígito_inicial_móvil_o_None)
LONGITUDES_VALIDAS = {
    "Perú": (9, "9"),
    "Chile": (9, "9"),
    "Colombia": (10, "3"),
    "Bolivia": (8, "7"),
    "Argentina": (10, None),  # Puede llevar '9' móvil según formato, o no
    "Brasil": (11, "9"),      # DDD (2) + 9 + 8 dígitos
    "Uruguay": (8, "9"),
    "Paraguay": (9, "9"),
    "Ecuador": (9, "9"),
    "Venezuela": (10, "4"),
    "Panamá": (8, "6")
}
# --- REGEX ---
regex_email = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")

# --- FRASES A ELIMINAR DEL NOMBRE ---
frases_genericas = [
    "hoja de vida", "currículum vitae", "curriculum vitae",
    "curriculum", "cv de", "cv:", "cv ", "currículo", "curriculo",
    "currículo de", "curriculo de", "perfil profesional", "datos personales", "información personal"
    "Experiencia", "Formación", "Educación", "Habilidades", "Idiomas", "Contacto", "experiencia laboral",
    "informacion personal", "información de contacto", "datos de contacto", "educación", "habilidades", "idiomas"
    "Experiencia laboral", "Formación académica", "Educación formal", "Habilidades técnicas", "Idiomas y competencias",
    "Información de contacto", "Datos de contacto", "Información personal", "Datos personales"
]

# --- FUNCIONES ---
def limpiar_nombre(nombre):
    nombre_limpio = nombre.strip()
    nombre_minus = nombre_limpio.lower()
    for frase in frases_genericas:
        if frase in nombre_minus:
            nombre_minus = nombre_minus.replace(frase, "")
    return " ".join(nombre_minus.split()).title() or "Sin Nombre"

def normalizar_texto(txt):
    txt = txt.lower()
    txt = unicodedata.normalize('NFKD', txt)
    txt = txt.encode('ASCII', 'ignore').decode('utf-8')
    return txt

def deducir_prefijo_y_pais(telefono, texto):
    tel_digits = re.sub(r"\D", "", telefono)

    # Gating: descartar números demasiado cortos
    if len(tel_digits) < 8:
        print(f"[DEBUG] Descarta por corto: {tel_digits}")
        return "", "Desconocido", None

    texto_norm = normalizar_texto(texto)

    # Ventana local alrededor del número para contexto
    idx = texto.find(telefono)
    if idx != -1:
        start = max(0, idx - 60)
        end = min(len(texto), idx + len(telefono) + 60)
        ventana_norm = normalizar_texto(texto[start:end])
    else:
        ventana_norm = texto_norm  # fallback

    # País probable por texto (global)
    pais_texto = None
    for pais in PAISES:
        if any(normalizar_texto(pal) in texto_norm for pal in pais["palabras_clave"]):
            pais_texto = pais["nombre"]
            break

    contexto_positivo = ["telefono", "teléfono", "celular", "movil", "móvil", "contacto", "whatsapp"]
    contexto_negativo = ["oficina", "anexo", "ext", "empresa", "sede", "http", "https", "linkedin", "instagram"]

    mejor_pais = None
    mejor_puntaje = -10
    mejor_tb = (-1, -1, -1)  # (valid_strict_flag, prefijo_flag, pais_texto_match)

    for pais in PAISES:
        prefijo_num = pais["prefijo"].replace("+", "")
        longitud, inicial = LONGITUDES_VALIDAS[pais["nombre"]]

        puntaje = 0
        valid_strict_flag = 0
        prefijo_flag = 1 if tel_digits.startswith(prefijo_num) else 0
        pais_texto_match = 1 if (pais_texto and pais_texto == pais["nombre"]) else 0

        # --- Validación estricta (sin y con prefijo) + tolerancia ---
        if len(tel_digits) == longitud and (inicial is None or tel_digits.startswith(inicial)):
            puntaje += 4
            valid_strict_flag = 1
        elif tel_digits.startswith(prefijo_num):
            sin_prefijo = tel_digits[len(prefijo_num):]
            if len(sin_prefijo) == longitud and (inicial is None or sin_prefijo.startswith(inicial)):
                puntaje += 4
                valid_strict_flag = 1
            elif abs(len(sin_prefijo) - longitud) <= 2 and (inicial is None or sin_prefijo.startswith(inicial)):
                puntaje += 3

        # Bono por prefijo explícito
        if prefijo_flag:
            puntaje += 2

        # Patrón de móvil como bono
        patron_match = False
        try:
            if re.search(pais["patron_movil"], telefono):
                puntaje += 2
                patron_match = True
        except re.error:
            pass

        # Penalizar si no hay validación estricta ni patrón
        if valid_strict_flag == 0 and not patron_match:
            puntaje -= 3

        # Palabras clave del país en el texto (global)
        if any(normalizar_texto(pal) in texto_norm for pal in pais["palabras_clave"]):
            puntaje += 2

        # Coincidencia con país por texto
        if pais_texto_match:
            puntaje += 5

        # Contexto positivo/negativo en ventana local
        if any(ctx in ventana_norm for ctx in contexto_positivo):
            puntaje += 3
        if any(ctx in ventana_norm for ctx in contexto_negativo):
            puntaje -= 4

        # Repetición literal del teléfono
        if texto.count(telefono) > 1:
            puntaje += 2

        print(f"[DEBUG] Evaluando {tel_digits} como {pais['nombre']} -> puntaje {puntaje}")

        # Desempate: validación estricta > prefijo > país por texto
        tie_break = (valid_strict_flag, prefijo_flag, pais_texto_match)

        if (puntaje > mejor_puntaje) or (puntaje == mejor_puntaje and tie_break > mejor_tb):
            mejor_puntaje = puntaje
            mejor_pais = pais
            mejor_tb = tie_break

    # Decisión final: devolvemos el mejor candidato aunque no llegue a 10 puntos
    if mejor_pais:
        print(f"[DEBUG] Decisión {tel_digits}: {mejor_pais['nombre']} con puntaje {mejor_puntaje} TB{mejor_tb}")
        return mejor_pais["prefijo"], mejor_pais["nombre"], mejor_pais

    print(f"[DEBUG] Decisión {tel_digits}: Desconocido")
    return "", "Desconocido", None
    tel_digits = re.sub(r"\D", "", telefono)

    # 1) Gating inmediato: números demasiado cortos no son teléfonos
    if len(tel_digits) < 8:
        print(f"[DEBUG] Descarta por corto: {tel_digits}")
        return "", "Desconocido", None

    texto_norm = normalizar_texto(texto)

    # 2) Ventana local alrededor del candidato para contexto
    idx = texto.find(telefono)
    if idx != -1:
        start = max(0, idx - 60)
        end = min(len(texto), idx + len(telefono) + 60)
        ventana_norm = normalizar_texto(texto[start:end])
    else:
        ventana_norm = texto_norm  # fallback

    # País probable por texto (global, para pista principal)
    pais_texto = None
    for pais in PAISES:
        if any(normalizar_texto(pal) in texto_norm for pal in pais["palabras_clave"]):
            pais_texto = pais["nombre"]
            break

    contexto_positivo = ["telefono", "teléfono", "celular", "movil", "móvil", "contacto", "whatsapp"]
    contexto_negativo = ["oficina", "anexo", "ext", "empresa", "sede", "http", "https", "linkedin", "instagram"]

    mejor_pais = None
    mejor_puntaje = -10
    # Para desempates: (valid_strict_flag, pais_texto_match, prefijo_flag)
    mejor_tb = (-1, -1, -1)

    for pais in PAISES:
        prefijo_num = pais["prefijo"].replace("+", "")
        longitud, inicial = LONGITUDES_VALIDAS[pais["nombre"]]

        puntaje = 0
        valid_strict_flag = 0
        prefijo_flag = 1 if tel_digits.startswith(prefijo_num) else 0
        pais_texto_match = 1 if (pais_texto and pais_texto == pais["nombre"]) else 0

        # --- Validación estricta (sin y con prefijo) + tolerancia ---
        if len(tel_digits) == longitud and (inicial is None or tel_digits.startswith(inicial)):
            puntaje += 4
            valid_strict_flag = 1
        elif tel_digits.startswith(prefijo_num):
            sin_prefijo = tel_digits[len(prefijo_num):]
            if len(sin_prefijo) == longitud and (inicial is None or sin_prefijo.startswith(inicial)):
                puntaje += 4
                valid_strict_flag = 1
            elif abs(len(sin_prefijo) - longitud) <= 2 and (inicial is None or sin_prefijo.startswith(inicial)):
                puntaje += 3

        # Bono por prefijo explícito (no requisito)
        if prefijo_flag:
            puntaje += 2

        # Patrón de móvil como bono, no requisito
        try:
            if re.search(pais["patron_movil"], telefono):
                puntaje += 2
        except re.error:
            pass  # por si algún patrón está mal parametrizado

        # Palabras clave del país en el texto (global)
        if any(normalizar_texto(pal) in texto_norm for pal in pais["palabras_clave"]):
            puntaje += 2

        # Coincidencia con país por texto (pista principal)
        if pais_texto_match:
            puntaje += 5

        # Contexto positivo/negativo en ventana local
        if any(ctx in ventana_norm for ctx in contexto_positivo):
            puntaje += 3
        if any(ctx in ventana_norm for ctx in contexto_negativo):
            puntaje -= 4

        # Repetición literal del candidato
        if texto.count(telefono) > 1:
            puntaje += 2

        print(f"[DEBUG] Evaluando {tel_digits} como {pais['nombre']} -> puntaje {puntaje}")

        # Desempate determinista
        tie_break = (valid_strict_flag, prefijo_flag, pais_texto_match)

        if (puntaje > mejor_puntaje) or (puntaje == mejor_puntaje and tie_break > mejor_tb):
            mejor_puntaje = puntaje
            mejor_pais = pais
            mejor_tb = tie_break

    # Decisión final (no exigimos umbral, devolvemos el mejor candidato)
    if mejor_pais:
        print(f"[DEBUG] Decisión {tel_digits}: {mejor_pais['nombre']} con puntaje {mejor_puntaje} TB{mejor_tb}")
        return mejor_pais["prefijo"], mejor_pais["nombre"], mejor_pais

    print(f"[DEBUG] Decisión {tel_digits}: Desconocido")
    return "", "Desconocido", None
    tel_digits = re.sub(r"\D", "", telefono)
    texto_norm = normalizar_texto(texto)
    mejor_pais = None
    mejor_puntaje = 0

    # Detectar país probable por texto
    pais_texto = None
    for pais in PAISES:
        if any(normalizar_texto(pal) in texto_norm for pal in pais["palabras_clave"]):
            pais_texto = pais["nombre"]
            break

    contexto_positivo = ["telefono", "teléfono", "celular", "movil", "móvil", "contacto", "whatsapp"]
    contexto_negativo = ["oficina", "anexo", "ext", "empresa", "sede", "http", "https", "linkedin", "instagram"]

    for pais in PAISES:
        puntaje = 0
        prefijo_num = pais["prefijo"].replace("+", "")
        longitud, inicial = LONGITUDES_VALIDAS[pais["nombre"]]

        # --- Validación estricta tolerante ---
        # Caso 1: número sin prefijo
        if len(tel_digits) == longitud and (inicial is None or tel_digits.startswith(inicial)):
            puntaje += 4
        # Caso 2: número con prefijo exacto
        elif tel_digits.startswith(prefijo_num):
            sin_prefijo = tel_digits[len(prefijo_num):]
            if len(sin_prefijo) == longitud and (inicial is None or sin_prefijo.startswith(inicial)):
                puntaje += 4
        # Caso 3: tolerancia ±1 o 2 dígitos extra tras quitar prefijo
        elif tel_digits.startswith(prefijo_num):
            sin_prefijo = tel_digits[len(prefijo_num):]
            if abs(len(sin_prefijo) - longitud) <= 2 and (inicial is None or sin_prefijo.startswith(inicial)):
                puntaje += 3

        # Prefijo explícito en el número
        if tel_digits.startswith(prefijo_num):
            puntaje += 2

        # Patrón de móvil (bono extra, no requisito)
        if re.search(pais["patron_movil"], telefono):
            puntaje += 2

        # Palabras clave del país en el texto
        if any(normalizar_texto(pal) in texto_norm for pal in pais["palabras_clave"]):
            puntaje += 2

        # Coincidencia con el país detectado por texto
        if pais_texto and pais_texto == pais["nombre"]:
            puntaje += 5

        # Contexto positivo/negativo global
        if any(ctx in texto_norm for ctx in contexto_positivo):
            puntaje += 3
        if any(ctx in texto_norm for ctx in contexto_negativo):
            puntaje -= 4

        # Repetición literal del teléfono
        if texto.count(telefono) > 1:
            puntaje += 2

        # Debug de evaluación
        print(f"[DEBUG] Evaluando {tel_digits} como {pais['nombre']} -> puntaje {puntaje}")

        # Guardar mejor país
        if puntaje > mejor_puntaje:
            mejor_puntaje = puntaje
            mejor_pais = pais
        elif puntaje == mejor_puntaje and puntaje > 0:
            mejor_pais = None  # Empate

    # Umbral de lock confiable
    if mejor_pais and mejor_puntaje >= 10:
        return mejor_pais["prefijo"], mejor_pais["nombre"], mejor_pais
    elif mejor_pais:
        return mejor_pais["prefijo"], mejor_pais["nombre"], mejor_pais
    else:
        return "", "Desconocido", None
    tel_digits = re.sub(r"\D", "", telefono)
    texto_norm = normalizar_texto(texto)
    mejor_pais = None
    mejor_puntaje = 0

    # Detectar país probable por texto
    pais_texto = None
    for pais in PAISES:
        if any(normalizar_texto(pal) in texto_norm for pal in pais["palabras_clave"]):
            pais_texto = pais["nombre"]
            break

    contexto_positivo = ["telefono", "teléfono", "celular", "movil", "móvil", "contacto", "whatsapp"]
    contexto_negativo = ["oficina", "anexo", "ext", "empresa", "sede", "http", "https", "linkedin", "instagram"]

    for pais in PAISES:
        puntaje = 0
        prefijo_num = pais["prefijo"].replace("+", "")

        # Validación estricta: sin prefijo
        longitud, inicial = LONGITUDES_VALIDAS[pais["nombre"]]
        if len(tel_digits) == longitud and (inicial is None or tel_digits.startswith(inicial)):
            puntaje += 4
        # Validación estricta: con prefijo internacional
        elif len(tel_digits) == longitud + len(prefijo_num):
            sin_prefijo = tel_digits[len(prefijo_num):]
            if inicial is None or sin_prefijo.startswith(inicial):
                puntaje += 4

        # Prefijo explícito en el número
        if tel_digits.startswith(prefijo_num):
            puntaje += 2

        # Patrón de móvil (si lo tienes definido en PAISES)
        if re.search(pais["patron_movil"], telefono):
            puntaje += 2

        # Palabras clave del país en el texto
        if any(normalizar_texto(pal) in texto_norm for pal in pais["palabras_clave"]):
            puntaje += 2

        # Coincidencia con el país detectado por texto
        if pais_texto and pais_texto == pais["nombre"]:
            puntaje += 5

        # Contexto positivo/negativo global (si quieres, puedes hacerlo local al número)
        if any(ctx in texto_norm for ctx in contexto_positivo):
            puntaje += 3
        if any(ctx in texto_norm for ctx in contexto_negativo):
            puntaje -= 4

        # Repetición literal del teléfono (opcional)
        if texto.count(telefono) > 1:
            puntaje += 2

        # Guardar mejor país
        if puntaje > mejor_puntaje:
            mejor_puntaje = puntaje
            mejor_pais = pais
        elif puntaje == mejor_puntaje and puntaje > 0:
            mejor_pais = None  # Empate

    # Umbral de lock confiable
    if mejor_pais and mejor_puntaje >= 10:
        return mejor_pais["prefijo"], mejor_pais["nombre"], mejor_pais
    elif mejor_pais:
        return mejor_pais["prefijo"], mejor_pais["nombre"], mejor_pais
    else:
        return "", "Desconocido", None
    tel_digits = re.sub(r"\D", "", telefono)
    texto_norm = normalizar_texto(texto)
    mejor_pais = None
    mejor_puntaje = 0

    # Configuración de validación estricta por país
    longitudes_validas = {
        "Perú": (9, "9"),
        "Chile": (9, "9"),
        "Colombia": (10, "3"),
        "Bolivia": (8, "7"),
        "Argentina": (10, None),  # Puede empezar con 9 o no
        "Brasil": (11, "9"),
        "Uruguay": (8, "9"),
        "Paraguay": (9, "9"),
        "Ecuador": (9, "9"),
        "Venezuela": (10, "4"),
        "Panamá": (8, "6")
    }

    # Detectar país probable por texto
    pais_texto = None
    for pais in PAISES:
        for palabra in pais["palabras_clave"]:
            if normalizar_texto(palabra) in texto_norm:
                pais_texto = pais["nombre"]
                break
        if pais_texto:
            break

    # Palabras de contexto
    contexto_positivo = ["telefono", "teléfono", "celular", "movil", "móvil", "contacto", "whatsapp"]
    contexto_negativo = ["oficina", "anexo", "ext", "empresa", "sede", "http", "https", "linkedin", "instagram"]

    for pais in PAISES:
        puntaje = 0
        prefijo_num = pais["prefijo"].replace("+", "")

        # Validación estricta de longitud y dígito inicial
        longitud, inicial = longitudes_validas[pais["nombre"]]
        if len(tel_digits) == longitud and (inicial is None or tel_digits.startswith(inicial)):
            puntaje += 4  # Validación estricta

        # Prefijo explícito
        if tel_digits.startswith(prefijo_num):
            puntaje += 2

        # Patrón de móvil
        patron_movil_match = bool(re.search(pais["patron_movil"], telefono))
        if patron_movil_match:
            puntaje += 2

        # Palabras clave en texto
        palabra_clave_match = any(normalizar_texto(palabra) in texto_norm for palabra in pais["palabras_clave"])
        if palabra_clave_match:
            puntaje += 2

        # Coincidencia con país detectado por texto
        if pais_texto and pais_texto == pais["nombre"]:
            puntaje += 5

        # Contexto positivo
        for ctx in contexto_positivo:
            if ctx in texto_norm:
                puntaje += 3
                break

        # Contexto negativo
        for ctx in contexto_negativo:
            if ctx in texto_norm:
                puntaje -= 4
                break

        # Repetición del número en el texto
        if texto.count(telefono) > 1:
            puntaje += 2

        # Guardar mejor país
        if puntaje > mejor_puntaje:
            mejor_puntaje = puntaje
            mejor_pais = pais
        elif puntaje == mejor_puntaje and puntaje > 0:
            mejor_pais = None  # Empate

    # Umbral de lock confiable
    if mejor_pais and mejor_puntaje >= 10:
        return mejor_pais["prefijo"], mejor_pais["nombre"], mejor_pais
    elif mejor_pais:
        return mejor_pais["prefijo"], mejor_pais["nombre"], mejor_pais
    else:
        return "", "Desconocido", None
    tel_digits = re.sub(r"\D", "", telefono)
    texto_norm = normalizar_texto(texto)
    mejor_pais = None
    mejor_puntaje = 0

    for pais in PAISES:
        puntaje = 0
        prefijo_num = pais["prefijo"].replace("+", "")

        # Prefijo explícito
        if tel_digits.startswith(prefijo_num):
            puntaje += 3

        # Patrón de móvil
        patron_movil_match = bool(re.search(pais["patron_movil"], telefono))
        if patron_movil_match:
            puntaje += 2

        # Otros patrones de teléfono
        patron_tel_match = False
        for patron in pais["patrones_tel"]:
            if re.search(patron, telefono):
                puntaje += 1
                patron_tel_match = True
                break

        # Palabras clave
        palabra_clave_match = False
        for palabra in pais["palabras_clave"]:
            if normalizar_texto(palabra) in texto_norm:
                puntaje += 2
                palabra_clave_match = True
                break

        # --- BONO DOBLE CHECK ---
        # Si hay patrón de teléfono y palabra clave del mismo país, sumar bono alto
        if (patron_movil_match or patron_tel_match) and palabra_clave_match:
            puntaje += 5  # Bono fuerte por coincidencia perfecta

        # Guardar mejor país
        if puntaje > mejor_puntaje:
            mejor_puntaje = puntaje
            mejor_pais = pais
        elif puntaje == mejor_puntaje and puntaje > 0:
            mejor_pais = None  # Empate

    if mejor_pais:
        return mejor_pais["prefijo"], mejor_pais["nombre"], mejor_pais
    else:
        return "", "Desconocido", None

def normalizar_telefono(telefono, prefijo):
    solo_digitos = re.sub(r"\D", "", telefono)
    if prefijo and not solo_digitos.startswith(prefijo.replace("+", "")):
        return prefijo + solo_digitos
    return f"+{solo_digitos}" if solo_digitos else ""
def detectar_pais_por_texto(texto):
    texto_norm = normalizar_texto(texto)
    for pais in PAISES:
        if any(normalizar_texto(pal) in texto_norm for pal in pais["palabras_clave"]):
            return pais["nombre"]
    return None
def extraer_contactos(carpeta_entrada):
    contactos = []
    # Regex ultra permisiva para capturar cualquier número largo
    regex_num_amplio = re.compile(
        r"(?:\+?\d[\d\s\u00A0().\-\u2010\u2011]{6,})",
        re.UNICODE
    )

    for archivo in os.listdir(carpeta_entrada):
        if archivo.lower().endswith(".pdf"):
            ruta = os.path.join(carpeta_entrada, archivo)
            with pdfplumber.open(ruta) as pdf:
                texto = " ".join([page.extract_text() or "" for page in pdf.pages])
                texto_norm = normalizar_texto(texto)
                emails = regex_email.findall(texto)
                texto_sin_emails = regex_email.sub("", texto)

                candidatos = []
                # --- Captura amplia inicial ---
                for match in regex_num_amplio.finditer(texto_sin_emails):
                    numero_raw = match.group()
                    numero_limpio = re.sub(r"\D", "", numero_raw)
                    print(f"[DEBUG] Capturado: '{numero_raw}' -> limpio: '{numero_limpio}'")
                    if len(numero_limpio) >= 7:
                        candidatos.append(numero_raw)

                telefono_final, pais_final = "Sin Teléfono", "Sin País"

                if candidatos:
                    # País global por texto
                    pais_texto_global = detectar_pais_por_texto(texto)
                    mejor = None
                    best_key = None

                    for cand in candidatos:
                        prefijo, pais_detectado, pais_obj = deducir_prefijo_y_pais(cand, texto)
                        if not pais_obj or pais_detectado == "Desconocido":
                            continue

                        numero_limpio = re.sub(r"\D", "", cand)
                        prefijo_num = pais_obj["prefijo"].replace("+", "")
                        longitud, inicial = LONGITUDES_VALIDAS[pais_detectado]

                        # Flags de validación
                        tiene_prefijo = numero_limpio.startswith(prefijo_num)
                        sin_prefijo = numero_limpio[len(prefijo_num):] if tiene_prefijo else numero_limpio
                        match_len_sin_pref = len(sin_prefijo) == longitud
                        match_inicial = (inicial is None) or sin_prefijo.startswith(inicial)
                        es_movil_del_pais = match_len_sin_pref and match_inicial

                        # Contexto local ±60 chars
                        idx = texto.find(cand)
                        if idx != -1:
                            start = max(0, idx - 60)
                            end = min(len(texto), idx + len(cand) + 60)
                            ventana_norm = normalizar_texto(texto[start:end])
                        else:
                            ventana_norm = normalizar_texto(texto)

                        # Anti-documentos
                        contexto_doc = ["dni", "documento", "cedula", "cédula", "ruc", "nif", "rut", "identidad", "id"]
                        hay_contexto_doc = any(t in ventana_norm for t in contexto_doc)
                        es_patron_doc = False
                        if pais_detectado == "Perú":
                            if re.match(r"^(10|20)\d{9}$", numero_limpio):  # RUC
                                es_patron_doc = True
                            if len(numero_limpio) == 8 and not tiene_prefijo:
                                es_patron_doc = True

                        coincide_pais_texto = 1 if (pais_texto_global and pais_detectado == pais_texto_global) else 0
                        es_corto = len(numero_limpio) <= 8

                        # Ranking determinista
                        rank_key = (
                            coincide_pais_texto,
                            1 if es_movil_del_pais else 0,
                            1 if tiene_prefijo else 0,
                            1 if (not es_patron_doc and not hay_contexto_doc) else 0,
                            len(numero_limpio)
                        )

                        if es_corto and coincide_pais_texto == 0 and pais_texto_global:
                            rank_key = (rank_key[0], rank_key[1], rank_key[2], 0, rank_key[4])

                        print(f"[DEBUG] Selección: '{cand}' -> País {pais_detectado} "
                              f"rank={rank_key} (movil={es_movil_del_pais}, prefijo={tiene_prefijo}, doc={es_patron_doc or hay_contexto_doc})")

                        if (best_key is None) or (rank_key > best_key):
                            best_key = rank_key
                            mejor = (cand, prefijo, pais_detectado)

                    if mejor:
                        cand, prefijo, pais_detectado = mejor
                        telefono_final = normalizar_telefono(cand, prefijo)
                        pais_final = pais_detectado
                        print(f"[DEBUG] Ganador (ranking): '{cand}' -> País: {pais_final}, key={best_key}")
                else:
                    # Respaldo por texto
                    _, pais_detectado_txt, _ = deducir_prefijo_y_pais("", texto)
                    pais_final = pais_detectado_txt

                nombre_limpio = limpiar_nombre(
                    next((line.strip() for line in texto.splitlines() if line.strip()), "Sin Nombre")
                )

                contactos.append({
                    "nombre": nombre_limpio,
                    "email": emails[0] if emails else "Sin Correo",
                    "telefono": telefono_final,
                    "pais": pais_final
                })
    return contactos

    contactos = []
    # Regex ultra permisiva para capturar cualquier número largo
    regex_num_amplio = re.compile(
        r"(?:\+?\d[\d\s\u00A0().\-\u2010\u2011]{6,})",
        re.UNICODE
    )

    for archivo in os.listdir(carpeta_entrada):
        if archivo.lower().endswith(".pdf"):
            ruta = os.path.join(carpeta_entrada, archivo)
            with pdfplumber.open(ruta) as pdf:
                texto = " ".join([page.extract_text() or "" for page in pdf.pages])
                texto_norm = normalizar_texto(texto)
                emails = regex_email.findall(texto)
                texto_sin_emails = regex_email.sub("", texto)

                candidatos = []
                # --- Captura amplia inicial ---
                for match in regex_num_amplio.finditer(texto_sin_emails):
                    numero_raw = match.group()
                    numero_limpio = re.sub(r"\D", "", numero_raw)
                    print(f"[DEBUG] Capturado: '{numero_raw}' -> limpio: '{numero_limpio}'")
                    if len(numero_limpio) >= 7:
                        candidatos.append(numero_raw)

                telefono_final, pais_final = "Sin Teléfono", "Sin País"

                if candidatos:
                    mejor_datos = None
                    mejor_puntaje = -1

                    for cand in candidatos:
                        prefijo, pais_detectado, pais_obj = deducir_prefijo_y_pais(cand, texto)
                        if pais_obj:
                            # Calcular puntaje básico
                            puntaje = 0
                            if pais_detectado != "Desconocido":
                                puntaje += 5
                            if prefijo:
                                puntaje += 2
                            numero_limpio = re.sub(r"\D", "", cand)
                            longitud, inicial = LONGITUDES_VALIDAS[pais_detectado]
                            if len(numero_limpio) in (longitud, longitud + len(prefijo.replace("+", ""))):
                                puntaje += 3

                            print(f"[DEBUG] Evaluado: '{cand}' -> País: {pais_detectado}, Puntaje: {puntaje}")

                            if puntaje > mejor_puntaje:
                                mejor_puntaje = puntaje
                                mejor_datos = (cand, prefijo, pais_detectado)

                    if mejor_datos:
                        cand, prefijo, pais_detectado = mejor_datos
                        telefono_final = normalizar_telefono(cand, prefijo)
                        pais_final = pais_detectado
                        print(f"[DEBUG] Ganador: '{cand}' -> País: {pais_final}, Puntaje: {mejor_puntaje}")
                else:
                    # Respaldo por texto
                    _, pais_detectado_txt, _ = deducir_prefijo_y_pais("", texto)
                    pais_final = pais_detectado_txt

                nombre_limpio = limpiar_nombre(
                    next((line.strip() for line in texto.splitlines() if line.strip()), "Sin Nombre")
                )

                contactos.append({
                    "nombre": nombre_limpio,
                    "email": emails[0] if emails else "Sin Correo",
                    "telefono": telefono_final,
                    "pais": pais_final
                })
    return contactos
    contactos = []
    # Regex ultra permisiva: captura cualquier secuencia con al menos 7 dígitos totales,
    # permitiendo espacios, saltos de línea, paréntesis, guiones y espacios Unicode
    regex_num_amplio = re.compile(
        r"(?:\+?\d[\d\s\u00A0().\-\u2010\u2011]{6,})",
        re.UNICODE
    )

    for archivo in os.listdir(carpeta_entrada):
        if archivo.lower().endswith(".pdf"):
            ruta = os.path.join(carpeta_entrada, archivo)
            with pdfplumber.open(ruta) as pdf:
                texto = " ".join([page.extract_text() or "" for page in pdf.pages])
                texto_norm = normalizar_texto(texto)
                emails = regex_email.findall(texto)
                texto_sin_emails = regex_email.sub("", texto)

                candidatos = []
                # --- Captura amplia inicial ---
                for match in regex_num_amplio.finditer(texto_sin_emails):
                    numero_raw = match.group()
                    numero_limpio = re.sub(r"\D", "", numero_raw)

                    # Debug: ver qué estamos capturando
                    print(f"[DEBUG] Capturado: '{numero_raw}' -> limpio: '{numero_limpio}'")

                  

                telefono_final, pais_final = "Sin Teléfono", "Sin País"

                if candidatos:
                    mejor_datos = None
                    mejor_puntaje = -1

                    for cand in candidatos:
                        prefijo, pais_detectado, pais_obj = deducir_prefijo_y_pais(cand, texto)
                        if pais_obj:
                            # Aquí podrías añadir debug de puntaje si lo calculas dentro
                            mejor_datos = (cand, prefijo, pais_detectado)
                            break  # Tomamos el primero válido para simplificar

                    if mejor_datos:
                        cand, prefijo, pais_detectado = mejor_datos
                        telefono_final = normalizar_telefono(cand, prefijo)
                        pais_final = pais_detectado
                else:
                    # Respaldo por texto
                    _, pais_detectado_txt, _ = deducir_prefijo_y_pais("", texto)
                    pais_final = pais_detectado_txt

                nombre_limpio = limpiar_nombre(
                    next((line.strip() for line in texto.splitlines() if line.strip()), "Sin Nombre")
                )

                contactos.append({
                    "nombre": nombre_limpio,
                    "email": emails[0] if emails else "Sin Correo",
                    "telefono": telefono_final,
                    "pais": pais_final
                })
    return contactos
    contactos = []
    # Regex amplia para capturar cualquier número largo con separadores
    regex_num_amplio = re.compile(r"(?:\+?\d[\d\s().-]{6,})")

    for archivo in os.listdir(carpeta_entrada):
        if archivo.lower().endswith(".pdf"):
            ruta = os.path.join(carpeta_entrada, archivo)
            with pdfplumber.open(ruta) as pdf:
                texto = " ".join([page.extract_text() or "" for page in pdf.pages])
                texto_norm = normalizar_texto(texto)
                emails = regex_email.findall(texto)
                texto_sin_emails = regex_email.sub("", texto)

                candidatos = []
                # Captura amplia inicial
                for match in regex_num_amplio.finditer(texto_sin_emails):
                    numero_raw = match.group()
                    numero_limpio = re.sub(r"\D", "", numero_raw)

                    # Validar contra cada país
                    for pais in PAISES:
                        longitud, inicial = LONGITUDES_VALIDAS[pais["nombre"]]
                        if len(numero_limpio) == longitud and (inicial is None or numero_limpio.startswith(inicial)):
                            candidatos.append(numero_raw)
                            break  # Ya validó con un país

                telefono_final, pais_final = "Sin Teléfono", "Sin País"

                if candidatos:
                    # Elegir el mejor candidato usando deducir_prefijo_y_pais con scoring
                    mejor_puntaje = -1
                    mejor_datos = None
                    for cand in candidatos:
                        prefijo, pais_detectado, pais_obj = deducir_prefijo_y_pais(cand, texto)
                        if pais_obj:
                            # Aquí deducir_prefijo_y_pais ya devuelve el puntaje implícito
                            # Podemos usar el lock confiable si lo implementaste dentro
                            # Para simplificar, priorizamos el primero con país válido
                            mejor_datos = (cand, prefijo, pais_detectado)
                            break
                    if mejor_datos:
                        cand, prefijo, pais_detectado = mejor_datos
                        telefono_final = normalizar_telefono(cand, prefijo)
                        pais_final = pais_detectado
                else:
                    # Respaldo por texto
                    _, pais_detectado_txt, _ = deducir_prefijo_y_pais("", texto)
                    pais_final = pais_detectado_txt

                nombre_limpio = limpiar_nombre(
                    next((line.strip() for line in texto.splitlines() if line.strip()), "Sin Nombre")
                )

                contactos.append({
                    "nombre": nombre_limpio,
                    "email": emails[0] if emails else "Sin Correo",
                    "telefono": telefono_final,
                    "pais": pais_final
                })
    return contactos
    contactos = []
    palabras_contexto = ["telefono", "teléfono", "celular", "movil", "móvil", "contacto", "whatsapp"]

    for archivo in os.listdir(carpeta_entrada):
        if archivo.lower().endswith(".pdf"):
            ruta = os.path.join(carpeta_entrada, archivo)
            with pdfplumber.open(ruta) as pdf:
                texto = " ".join([page.extract_text() or "" for page in pdf.pages])
                texto_norm = normalizar_texto(texto)
                emails = regex_email.findall(texto)
                texto_sin_emails = regex_email.sub("", texto)

                candidatos = []

                for pais in PAISES:
                    for match in re.finditer(pais["patron_movil"], texto_sin_emails):
                        numero_raw = match.group()
                        numero_limpio = re.sub(r"\D", "", numero_raw)

                        # Validar longitud y dígito inicial
                        longitudes_validas = {
                            "Perú": (9, "9"),
                            "Chile": (9, "9"),
                            "Colombia": (10, "3"),
                            "Bolivia": (8, "7"),
                            "Argentina": (10, None),  # Puede empezar con 9 o no
                            "Brasil": (11, "9"),
                            "Uruguay": (8, "9"),
                            "Paraguay": (9, "9"),
                            "Ecuador": (9, "9"),
                            "Venezuela": (10, "4"),
                            "Panamá": (8, "6")
                        }

                        longitud, inicial = longitudes_validas[pais["nombre"]]
                        if len(numero_limpio) == longitud and (inicial is None or numero_limpio.startswith(inicial)):
                            # Verificar contexto
                            inicio = max(0, match.start() - 30)
                            fin = min(len(texto_norm), match.end() + 30)
                            ventana = texto_norm[inicio:fin]
                            en_contexto = any(ctx in ventana for ctx in palabras_contexto)

                            candidatos.append((numero_raw, pais, en_contexto))

                telefono_final, pais_final = "Sin Teléfono", "Sin País"

                if candidatos:
                    # Priorizar por contexto, luego por prefijo
                    candidatos.sort(key=lambda x: (x[2], x[1]["prefijo"] in x[0]), reverse=True)
                    numero_ref, pais_ref, en_contexto_ref = candidatos[0]
                    prefijo, pais_detectado, pais_obj = deducir_prefijo_y_pais(numero_ref, texto)
                    if pais_obj:
                        telefono_final = normalizar_telefono(numero_ref, prefijo)
                        pais_final = pais_detectado
                else:
                    # Respaldo por texto
                    _, pais_detectado_txt, _ = deducir_prefijo_y_pais("", texto)
                    pais_final = pais_detectado_txt

                nombre_limpio = limpiar_nombre(
                    next((line.strip() for line in texto.splitlines() if line.strip()), "Sin Nombre")
                )

                contactos.append({
                    "nombre": nombre_limpio,
                    "email": emails[0] if emails else "Sin Correo",
                    "telefono": telefono_final,
                    "pais": pais_final
                })
    return contactos
    contactos = []
    palabras_contexto = ["telefono", "teléfono", "celular", "movil", "móvil", "contacto"]

    for archivo in os.listdir(carpeta_entrada):
        if archivo.lower().endswith(".pdf"):
            ruta = os.path.join(carpeta_entrada, archivo)
            with pdfplumber.open(ruta) as pdf:
                texto = " ".join([page.extract_text() or "" for page in pdf.pages])
                texto_norm = normalizar_texto(texto)
                emails = regex_email.findall(texto)
                texto_sin_emails = regex_email.sub("", texto)

                candidatos = []
                for pais in PAISES:
                    for match in re.finditer(pais["patron_movil"], texto_sin_emails):
                        numero = match.group()
                        # Verificar contexto: 30 caracteres antes y después
                        inicio = max(0, match.start() - 30)
                        fin = min(len(texto_norm), match.end() + 30)
                        ventana = texto_norm[inicio:fin]
                        en_contexto = any(ctx in ventana for ctx in palabras_contexto)
                        candidatos.append((numero, en_contexto))

                telefono_final, pais_final = "Sin Teléfono", "Sin País"

                if candidatos:
                    # Usar el primer móvil encontrado como referencia
                    numero_ref, en_contexto_ref = candidatos[0]
                    prefijo, pais_detectado, pais_obj = deducir_prefijo_y_pais(numero_ref, texto)

                    if pais_obj:
                        telefono_final = normalizar_telefono(numero_ref, prefijo)
                        pais_final = pais_detectado
                else:
                    # No hay móviles, intentar detectar país solo por texto
                    _, pais_detectado_txt, _ = deducir_prefijo_y_pais("", texto)
                    pais_final = pais_detectado_txt

                nombre_limpio = limpiar_nombre(
                    next((line.strip() for line in texto.splitlines() if line.strip()), "Sin Nombre")
                )

                contactos.append({
                    "nombre": nombre_limpio,
                    "email": emails[0] if emails else "Sin Correo",
                    "telefono": telefono_final,
                    "pais": pais_final
                })
    return contactos
    contactos = []
    for archivo in os.listdir(carpeta_entrada):
        if archivo.lower().endswith(".pdf"):
            ruta = os.path.join(carpeta_entrada, archivo)
            with pdfplumber.open(ruta) as pdf:
                texto = " ".join([page.extract_text() or "" for page in pdf.pages])
                emails = regex_email.findall(texto)
                texto_sin_emails = regex_email.sub("", texto)

                # --- Buscar solo móviles válidos según patrones de cada país ---
                candidatos = []
                for pais in PAISES:
                    encontrados = re.findall(pais["patron_movil"], texto_sin_emails)
                    candidatos.extend(encontrados)

                telefono_final, pais_final = "Sin Teléfono", "Sin País"

                if candidatos:
                    # Usar el primer móvil encontrado como referencia
                    prefijo, pais_detectado, pais_obj = deducir_prefijo_y_pais(candidatos[0], texto)
                    if pais_obj:
                        telefono_final = normalizar_telefono(candidatos[0], prefijo)
                        pais_final = pais_detectado
                else:
                    # No hay móviles, intentar detectar país solo por texto
                    _, pais_detectado_txt, _ = deducir_prefijo_y_pais("", texto)
                    pais_final = pais_detectado_txt

                nombre_limpio = limpiar_nombre(
                    next((line.strip() for line in texto.splitlines() if line.strip()), "Sin Nombre")
                )

                contactos.append({
                    "nombre": nombre_limpio,
                    "email": emails[0] if emails else "Sin Correo",
                    "telefono": telefono_final,
                    "pais": pais_final
                })
    return contactos
    contactos = []
    for archivo in os.listdir(carpeta_entrada):
        if archivo.lower().endswith(".pdf"):
            ruta = os.path.join(carpeta_entrada, archivo)
            with pdfplumber.open(ruta) as pdf:
                texto = " ".join([page.extract_text() or "" for page in pdf.pages])
                emails = regex_email.findall(texto)
                texto_sin_emails = regex_email.sub("", texto)
                candidatos = regex_num_generico.findall(texto_sin_emails)

                telefono_final, pais_final = "Sin Teléfono", "Sin País"

                # --- Detectar país aunque no haya teléfono ---
                pais_detectado = "Sin País"
                prefijo_detectado = ""
                pais_obj_detectado = None

                if candidatos:
                    # Intentar deducir país usando el primer número
                    prefijo, pais_detectado, pais_obj = deducir_prefijo_y_pais(candidatos[0], texto)
                    if pais_obj:
                        moviles = [c for c in candidatos if re.search(pais_obj["patron_movil"], c)]
                        fijos = [c for c in candidatos if c not in moviles]
                        if moviles:
                            telefono_final = normalizar_telefono(moviles[0], prefijo)
                        elif fijos:
                            telefono_final = normalizar_telefono(fijos[0], prefijo)
                        pais_final = pais_detectado
                        prefijo_detectado = prefijo
                        pais_obj_detectado = pais_obj
                    else:
                        # No se detectó país por número, intentar solo por texto
                        _, pais_detectado_txt, pais_obj_txt = deducir_prefijo_y_pais("", texto)
                        pais_final = pais_detectado_txt
                else:
                    # No hay teléfono, intentar detectar país solo por texto
                    _, pais_detectado_txt, pais_obj_txt = deducir_prefijo_y_pais("", texto)
                    pais_final = pais_detectado_txt

                nombre_limpio = limpiar_nombre(
                    next((line.strip() for line in texto.splitlines() if line.strip()), "Sin Nombre")
                )

                contactos.append({
                    "nombre": nombre_limpio,
                    "email": emails[0] if emails else "Sin Correo",
                    "telefono": telefono_final,
                    "pais": pais_final
                })
    return contactos
def generar_vcf(contactos, archivo_salida):
    with open(archivo_salida, "w", encoding="utf-8") as f:
        for c in contactos:
            if c["telefono"] != "Sin Teléfono" or c["email"] != "Sin Correo":
                f.write("BEGIN:VCARD\n")
                f.write("VERSION:3.0\n")
                f.write(f"FN:{c['nombre']}\n")
                if c["telefono"] != "Sin Teléfono":
                    f.write(f"TEL;TYPE=CELL:{c['telefono']}\n")
                if c["email"] != "Sin Correo":
                    f.write(f"EMAIL;TYPE=INTERNET:{c['email']}\n")
                f.write("END:VCARD\n")

def generar_csv(contactos, archivo_salida):
    # utf-8-sig para que Excel reconozca bien tildes/ñ
    with open(archivo_salida, "w", newline="", encoding="utf-8-sig") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Nombre", "Correo", "Teléfono", "País"])
        for c in contactos:
            writer.writerow([c["nombre"], c["email"], c["telefono"], c["pais"]])

# --- INTERFAZ / CONTROL ---
def procesar_cvs():
    entrada = entrada_var.get()
    salida = salida_var.get()
    if not entrada or not salida:
        messagebox.showerror("Error", "Debes seleccionar ambas carpetas.")
        return

    try:
        contactos = extraer_contactos(entrada)
    except Exception as e:
        messagebox.showerror("Error de procesamiento", f"Ocurrió un error al procesar los PDFs:\n{e}")
        return

    if contactos:
        try:
            if not os.path.exists(salida):
                os.makedirs(salida)
            generar_vcf(contactos, os.path.join(salida, "contactos.vcf"))
            generar_csv(contactos, os.path.join(salida, "contactos.csv"))
            messagebox.showinfo("Listo", f"Archivos generados en:\n{salida}\nTotal contactos: {len(contactos)}")
        except Exception as e:
            messagebox.showerror("Error de guardado", f"No se pudieron guardar los archivos:\n{e}")
    else:
        messagebox.showinfo("Sin datos", "No se encontraron datos de contacto en los PDFs.")

# --- INTERFAZ TKINTER COMPLETA ---
root = tk.Tk()
root.title("Extractor de Contactos desde CVs")

# Variables de interfaz
entrada_var = tk.StringVar()
salida_var = tk.StringVar()

# Fila 1: Carpeta de entrada
tk.Label(root, text="Carpeta de entrada:").grid(row=0, column=0, padx=6, pady=6, sticky="e")
tk.Entry(root, textvariable=entrada_var, width=50).grid(row=0, column=1, padx=6, pady=6, sticky="we")
tk.Button(root, text="Examinar", command=lambda: entrada_var.set(filedialog.askdirectory())).grid(row=0, column=2, padx=6, pady=6)

# Fila 2: Carpeta de salida
tk.Label(root, text="Carpeta de salida:").grid(row=1, column=0, padx=6, pady=6, sticky="e")
tk.Entry(root, textvariable=salida_var, width=50).grid(row=1, column=1, padx=6, pady=6, sticky="we")
tk.Button(root, text="Examinar", command=lambda: salida_var.set(filedialog.askdirectory())).grid(row=1, column=2, padx=6, pady=6)

# Fila 3: Botón procesar
tk.Button(root, text="Procesar CVs", command=procesar_cvs).grid(row=2, column=1, pady=10)

# Ajustes de expansión de columnas
root.grid_columnconfigure(1, weight=1)

# Lanzar interfaz
root.mainloop()