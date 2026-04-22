from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.core.credentials import AzureKeyCredential
from azure.ai.vision.imageanalysis.models import VisualFeatures
from dotenv import load_dotenv
from datetime import date

import os
import re

load_dotenv()


def buscar_numero_dni(texto):
    """
    Busca un número de DNI (8 dígitos + letra, posiblemente separados por espacio).
    Devuelve el DNI sin espacios o None si no se encuentra.
    """
    match = re.search(r"\b(\d{8})\s?([A-Z])\b", texto)
    if match:
        return match.group(1) + match.group(2)
    return None


def buscar_fechas(texto):
    """
    Busca todas las fechas en formato dd mm yyyy en el texto.
    Devuelve una lista de objetos date ordenada de más antigua a más reciente.
    """
    matches = re.findall(r"\b(\d{2})\s(\d{2})\s(\d{4})\b", texto)
    fechas = []
    for dia, mes, anio in matches:
        try:
            fechas.append(date(int(anio), int(mes), int(dia)))
        except ValueError:
            continue
    fechas.sort()
    return fechas


def buscar_sexo(texto):
    """
    Busca una letra F o M suelta en el texto.
    Devuelve 'F', 'M' o None.
    """
    match = re.search(r"\bF\b|\bM\b", texto)
    if match:
        return match.group()
    return None


def obtener_estado(fecha_caducidad, edad, sexo):
    """
    Determina el estado del DNI según la fecha de caducidad, edad y sexo.
    Devuelve:
      - 1 si el DNI está caducado o faltan datos importantes
      - 2 si el DNI está en vigor y tiene todos los datos completos
    """

    if fecha_caducidad is None or edad is None or sexo is None:
        return 1

    return 2 if fecha_caducidad >= date.today() else 1


def obtener_texto_completo(resultado):
    """
    Extrae el texto completo del resultado de análisis de imagen.
    Devuelve el texto como una sola cadena.
    """
    texto_completo = ""
    if resultado.read is not None:
        for block in resultado.read.blocks:
            for line in block.lines:
                texto_completo += line.text + "\n"
    return texto_completo


def calcular_edad(fecha_nacimiento):
    """
    Calcula la edad a partir de la fecha de nacimiento.
    Devuelve la edad como un entero.
    """
    hoy = date.today()
    return (
        hoy.year
        - fecha_nacimiento.year
        - ((hoy.month, hoy.day) < (fecha_nacimiento.month, fecha_nacimiento.day))
    )


def comprobar_dni(fichero):
    """
    Comprueba el DNI.
    Devuelve una tupla (código, fecha_caducidad, edad, sexo):
      - código: 0 (no válido), 1 (caducado o datos incompletos), 2 (en vigor y completo)
      - fecha_caducidad: date o None
      - edad: int o None
      - sexo: 'F', 'M' o None
    """
    URL = os.getenv("URL_COMPUTER_VISION")
    KEY = os.getenv("COMPUTER_VISION")

    with open(fichero, "rb") as f:
        imagen_dni = f.read()

    client = ImageAnalysisClient(endpoint=URL, credential=AzureKeyCredential(KEY))
    resultado = client.analyze(
        image_data=imagen_dni, visual_features=[VisualFeatures.READ]
    )

    texto_completo = obtener_texto_completo(resultado)

    numero_dni = buscar_numero_dni(texto_completo)
    if numero_dni is None:
        return (0, None, None, None)

    fechas = buscar_fechas(texto_completo)
    fecha_caducidad = None
    edad = None

    if len(fechas) >= 2:
        fecha_nacimiento = fechas[0]
        fecha_caducidad = fechas[-1]
        edad = calcular_edad(fecha_nacimiento)
    elif len(fechas) == 1:
        if fechas[0] < date.today():
            fecha_nacimiento = fechas[0]
            edad = calcular_edad(fecha_nacimiento)
        else:
            fecha_caducidad = fechas[0]

    sexo = buscar_sexo(texto_completo)

    codigo = obtener_estado(fecha_caducidad, edad, sexo)

    return (codigo, fecha_caducidad, edad, sexo)
