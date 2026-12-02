from itertools import product
from src.validaciones import ErrorConsulta, EvidenciaImposible, validar_consulta

def probabilidad_conjunta(modelo, asignacion):
    if set(asignacion) != set(modelo.variables):
        raise ErrorConsulta("La asignación debe incluir todas las variables.")
    if any(type(s) is not int or s not in (0, 1) for s in asignacion.values()):
        raise ErrorConsulta("Cada estado debe ser 0 o 1.")

    probabilidad = 1.0
    for variable in modelo.orden_topologico:
        estado = asignacion[variable]
        probabilidad *= modelo.probabilidad(variable, estado, asignacion)
    return probabilidad


def inferir_enumeracion(modelo, consulta, evidencias=None):
    evidencias = validar_consulta(modelo, consulta, evidencias)
    ocultas = [v for v in modelo.variables if v != consulta and v not in evidencias]
    masas = {}

    # Para cada estado de la consulta se suman las posibilidades de las ocultas.
    for estado in (0, 1):
        suma = 0.0
        for valores in product((0, 1), repeat=len(ocultas)):
            asignacion = evidencias.copy()
            asignacion[consulta] = estado
            asignacion.update(zip(ocultas, valores))
            suma += probabilidad_conjunta(modelo, asignacion)
        masas[estado] = suma

    total = masas[0] + masas[1]
    if total == 0:
        raise EvidenciaImposible("La evidencia tiene probabilidad cero.")

    # Normalización: dividir las dos masas por la probabilidad de la evidencia.
    return {0: masas[0] / total, 1: masas[1] / total}
