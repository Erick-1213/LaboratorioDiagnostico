from src.enumeracion import inferir_enumeracion
from src.verificacion import inferir_eliminacion

TOLERANCIA = 1e-8


def comparar(modelo, consulta, evidencias=None):
    if evidencias is None:
        evidencias = {}

    enumeracion = inferir_enumeracion(modelo, consulta, evidencias)
    eliminacion = inferir_eliminacion(modelo, consulta, evidencias)
    diferencias = {
        0: abs(enumeracion[0] - eliminacion[0]),
        1: abs(enumeracion[1] - eliminacion[1]),
    }
    coinciden = max(diferencias.values()) <= TOLERANCIA

    return {
        "consulta": consulta,
        "evidencias": evidencias.copy(),
        "ocultas": [
            v for v in modelo.variables if v != consulta and v not in evidencias
        ],
        "enumeracion": enumeracion,
        "eliminacion": eliminacion,
        "diferencias": diferencias,
        "estado": "Coinciden" if coinciden else "Difieren",
    }
