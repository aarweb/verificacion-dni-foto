import os
from analizador_dni import comprobar_dni
from reconocimiento_facial.foto import comprobar_foto

DIRECTORIO_IMAGENES = "validar"
EXTENSIONES_VALIDAS = [".jpg", ".png"]
NOMBRE_IMAGEN_DNI = "dni"
NOMBRE_IMAGEN_FOTO = "foto"


def comprobar_ficheros() -> tuple[bool, str | None, str | None]:
    """
    Comprueba que estan disponibles las imagenes necesarias.
    Devuelve una tupla (ficheros_disponibles, nombre_dni, nombre_foto).
    """
    if not os.path.exists(DIRECTORIO_IMAGENES):
        print(f"El directorio '{DIRECTORIO_IMAGENES}' no existe.")
        return False, None, None

    archivos = os.listdir(DIRECTORIO_IMAGENES)

    imagen_dni = None
    imagen_foto = None

    for archivo in archivos:
        nombre_archivo, extension = os.path.splitext(archivo)

        if extension.lower() in EXTENSIONES_VALIDAS:
            if nombre_archivo.lower() == NOMBRE_IMAGEN_DNI:
                imagen_dni = archivo
            elif nombre_archivo.lower() == NOMBRE_IMAGEN_FOTO:
                imagen_foto = archivo

        if imagen_dni and imagen_foto:
            break

    if not imagen_dni:
        print(
            f"No se encontró la imagen del DNI con el nombre '{NOMBRE_IMAGEN_DNI}' y extensiones válidas."
        )
        return False, None, None

    if not imagen_foto:
        print(
            f"No se encontró la imagen de la foto con el nombre '{NOMBRE_IMAGEN_FOTO}' y extensiones válidas."
        )
        return False, None, None

    return True, imagen_dni, imagen_foto


def main():
    ficheros_disponibles, imagen_dni, imagen_foto = comprobar_ficheros()

    if not ficheros_disponibles:
        print("No se encontraron las imágenes necesarias")
        return

    ruta_dni = os.path.join(DIRECTORIO_IMAGENES, imagen_dni)
    ruta_foto = os.path.join(DIRECTORIO_IMAGENES, imagen_foto)

    codigo, fecha_caducidad, edad_dni, sexo_dni = comprobar_dni(ruta_dni)

    if codigo == 0:
        print("El documento proporcionado no es un DNI válido")
        return
    elif codigo == 1:
        print("El DNI está caducado o no se han podido identificar todos los datos")
        return

    genero_foto, edad_foto = comprobar_foto(ruta_foto)

    if genero_foto is None:
        print("No se ha podido analizar la foto del cliente")
        return

    if sexo_dni == genero_foto and abs(edad_dni - edad_foto) <= 10:
        print("El cliente coincide con los datos del DNI")
    else:
        print("El cliente no coincide con los datos del DNI")

    print(f"DNI: sexo={sexo_dni}, edad={edad_dni}, caducidad={fecha_caducidad}")
    print(f"Foto: sexo={genero_foto}, edad={edad_foto}")


if __name__ == "__main__":
    main()
