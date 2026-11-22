"""Validación compartida de entradas y distribuciones, sin inferencia."""

import math
from collections.abc import Mapping


class ErrorModelo(ValueError):
    """La estructura o las probabilidades de la red son inválidas."""


class ErrorConsulta(ValueError):
    """La consulta contiene variables o estados inválidos."""


class EvidenciaImposible(ErrorConsulta):
    """P(e)=0: la probabilidad condicional no está definida."""


def validar_distribucion(valores):
    if not isinstance(valores, (list, tuple)) or len(valores) != 2:
        raise ErrorModelo(
            "Cada distribución debe tener dos probabilidades: [P(0), P(1)]."
        )
    if any(
        type(p) not in (int, float) or not math.isfinite(p) or not 0 <= p <= 1
        for p in valores
    ):
        raise ErrorModelo("Las probabilidades deben ser números finitos entre 0 y 1.")
    if not math.isclose(sum(valores), 1.0, rel_tol=0, abs_tol=1e-12):
        raise ErrorModelo("Cada distribución debe sumar 1.")


def validar_consulta(modelo, consulta, evidencias=None):
    if not isinstance(consulta, str) or consulta not in modelo.variables:
        raise ErrorConsulta(f"Variable de consulta desconocida: {consulta!r}.")
    if evidencias is None:
        evidencias = {}
    if not isinstance(evidencias, Mapping):
        raise ErrorConsulta(
            "Las evidencias deben ser un diccionario de estados binarios."
        )
    for variable, estado in evidencias.items():
        if variable not in modelo.variables:
            raise ErrorConsulta(f"Evidencia desconocida: {variable!r}.")
        if type(estado) is not int or estado not in (0, 1):
            raise ErrorConsulta(
                "Use 0 o 1; una variable desconocida debe omitirse de la evidencia."
            )
    if consulta in evidencias:
        raise ErrorConsulta("La variable consultada no puede ser también evidencia.")
    return dict(evidencias)
