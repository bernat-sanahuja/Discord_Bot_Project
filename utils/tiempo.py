from datetime import datetime


def obtener_fecha_hora_actual():
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def obtener_fecha_actual():
    return datetime.now().strftime("%d/%m/%Y")
