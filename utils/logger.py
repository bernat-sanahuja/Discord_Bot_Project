from config import RUTA_LOG_ENLACES, RUTA_LOGS
from utils.tiempo import obtener_fecha_hora_actual


def _anexar(ruta, texto):
    ruta.parent.mkdir(exist_ok=True)
    with open(ruta, "a", encoding="utf-8") as archivo:
        archivo.write(texto + "\n")


def log(mensaje):
    linea = f"{obtener_fecha_hora_actual()}: {mensaje}"
    print(linea)
    _anexar(RUTA_LOGS, linea)


# Los enlaces van a su propio archivo y sin print, para no llenar la consola
def log_enlaces(mensaje):
    _anexar(RUTA_LOG_ENLACES, f"{obtener_fecha_hora_actual()}: {mensaje}")


def separador():
    _anexar(RUTA_LOGS, "-" * 70)
