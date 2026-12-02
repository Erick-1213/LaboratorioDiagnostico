class ErrorModelo(ValueError):
    """Datos incorrectos de la red."""


class ErrorConsulta(ValueError):
    """Consulta o evidencia incorrecta."""


class EvidenciaImposible(ErrorConsulta):
    """La probabilidad de la evidencia es cero."""


def validar_distribucion(probabilidades):
    if len(probabilidades) != 2:
        raise ErrorModelo("Se necesitan P(0) y P(1).")
    for p in probabilidades:
        if type(p) not in (int, float) or not 0 <= p <= 1:
            raise ErrorModelo("Cada probabilidad debe estar entre 0 y 1.")
    if abs(sum(probabilidades) - 1) > 1e-12:
        raise ErrorModelo("P(0) y P(1) deben sumar 1.")


def validar_consulta(modelo, consulta, evidencias=None):
    if evidencias is None:
        evidencias = {}
    if consulta not in modelo.variables:
        raise ErrorConsulta("La variable consultada no existe.")
    if not isinstance(evidencias, dict):
        raise ErrorConsulta("Las evidencias deben ser un diccionario.")
    if consulta in evidencias:
        raise ErrorConsulta("La consulta no puede ser también una evidencia.")
    for variable, estado in evidencias.items():
        if variable not in modelo.variables:
            raise ErrorConsulta("Una variable de evidencia no existe.")
        if type(estado) is not int or estado not in (0, 1):
            raise ErrorConsulta("Las evidencias deben tener estado 0 o 1.")
    return evidencias.copy()
