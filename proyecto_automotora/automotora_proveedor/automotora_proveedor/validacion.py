from collections.abc import Mapping

from django.core.exceptions import ValidationError


CAMPOS_EDITABLES = ("patente", "marca", "modelo", "anio", "precio", "disponible")


def vehiculo_a_diccionario(vehiculo):
    # Elegimos qué datos del modelo forman parte de la respuesta HTTP.
    return {
        "id": vehiculo.id,
        "patente": vehiculo.patente,
        "marca": vehiculo.marca,
        "modelo": vehiculo.modelo,
        "anio": vehiculo.anio,
        "precio": vehiculo.precio,
        "disponible": vehiculo.disponible,
    }


def aplicar_datos(vehiculo, datos):
    # Tanto POST como PUT requieren los campos principales del vehículo.
    if not isinstance(datos, Mapping):
        return {"detail": ["Envía un objeto con los datos del vehículo."]}

    errores = {}
    for campo in CAMPOS_EDITABLES:
        if campo not in datos:
            if campo != "disponible":
                errores[campo] = ["Este campo es obligatorio."]
            continue

        valor = datos[campo]
        if campo in ("patente", "marca", "modelo"):
            if not isinstance(valor, str):
                errores[campo] = ["Ingresa un texto."]
                continue
            valor = valor.strip()
            if campo == "patente":
                valor = valor.upper()
        elif campo in ("anio", "precio"):
            # Los formularios envían texto. JSON también puede traer enteros.
            try:
                if type(valor) not in (int, str):
                    raise ValueError
                valor = int(valor)
            except ValueError:
                errores[campo] = ["Ingresa un número entero."]
                continue
        elif not isinstance(valor, bool):
            errores[campo] = ["Envía true o false."]
            continue

        setattr(vehiculo, campo, valor)

    if errores:
        return errores

    # Django comprueba longitud, rangos y unicidad antes de guardar.
    try:
        vehiculo.full_clean()
    except ValidationError as error:
        return error.message_dict
    return {}
