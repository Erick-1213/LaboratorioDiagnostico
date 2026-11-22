"""Inferencia exacta por enumeración sin bibliotecas de inferencia.

Implementación asistida por IA por petición expresa del equipo. Los parámetros
se obtienen del modelo común; los integrantes deben revisar el procedimiento.
"""

from collections.abc import Mapping
from itertools import product
from math import fsum, prod

from src.modelo import ModeloBayesiano
from src.validaciones import ErrorConsulta, EvidenciaImposible, validar_consulta


def probabilidad_conjunta(
    modelo: ModeloBayesiano, asignacion: Mapping[str, int]
) -> float:
    """Producto de factores locales para una asignación completa válida."""
    if not isinstance(asignacion, Mapping) or set(asignacion) != set(modelo.variables):
        raise ErrorConsulta(
            "La asignación conjunta debe incluir exactamente todas las variables."
        )
    if any(type(s) is not int or s not in (0, 1) for s in asignacion.values()):
        raise ErrorConsulta(
            "Todos los estados de la asignación deben ser enteros 0 o 1."
        )
    return prod(
        modelo.probabilidad(variable, asignacion[variable], asignacion)
        for variable in modelo.orden_topologico
    )


def inferir_enumeracion(
    modelo: ModeloBayesiano, consulta: str, evidencias: Mapping[str, int] | None = None
) -> dict[int, float]:
    """Devuelve P(X|e) = α Σ_Y P(X,e,Y) para ambos estados de X.

    Fija la evidencia, suma las masas de las ocultas para cada estado y
    normaliza una sola vez al final, sin modificar las entradas ni el modelo.
    """
    evidencias = validar_consulta(modelo, consulta, evidencias)
    ocultas = [
        v for v in modelo.orden_topologico if v != consulta and v not in evidencias
    ]
    masas = {}
    for estado in modelo.estados(consulta):
        terminos = []
        # Sin ocultas, product genera una única combinación vacía.
        for combinacion in product(*(modelo.estados(v) for v in ocultas)):
            asignacion = {
                **evidencias,
                consulta: estado,
                **dict(zip(ocultas, combinacion)),
            }
            terminos.append(probabilidad_conjunta(modelo, asignacion))
        masas[estado] = fsum(terminos)
    probabilidad_evidencia = fsum(masas.values())
    if probabilidad_evidencia <= 0:
        raise EvidenciaImposible(
            "La evidencia tiene probabilidad cero; posterior indefinida."
        )
    return {estado: masa / probabilidad_evidencia for estado, masa in masas.items()}
