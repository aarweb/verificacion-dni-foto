from reconocimiento_facial.model import predict_age_gender


def comprobar_foto(fichero):
    """
    Comprueba la foto del cliente usando el modelo de edad y género.
    Devuelve una tupla (género, edad):
      - género: 'F', 'M' o None (si error)
      - edad: int o 0 (si error)
    """
    try:
        resultado = predict_age_gender(fichero)
        genero = "F" if resultado["gender"] == "Female" else "M"
        edad = resultado["age"]
        print(f"Confianza del género: {resultado['gender_confidence']:.1%}")
        return (genero, edad)
    except Exception as e:
        print(f"Error en comprobar_foto: {e}")
        return (None, 0)
