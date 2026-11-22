"""Inferencia exacta mediante eliminación de variables de pgmpy."""

import math
from itertools import product

from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination
from pgmpy.models import DiscreteBayesianNetwork

from src.validaciones import EvidenciaImposible, validar_consulta


def construir_red(modelo):
    red = DiscreteBayesianNetwork()
    # Incluir también nodos aislados; las aristas por sí solas no los incorporan.
    red.add_nodes_from(modelo.variables)
    red.add_edges_from(modelo.aristas)
    for variable in modelo.orden_topologico:
        padres = modelo.padres(variable)
        # En TabularCPD el último padre cambia más rápido (producto cartesiano).
        columnas = list(product((0, 1), repeat=len(padres)))
        valores = [
            [
                modelo.probabilidad(variable, estado, dict(zip(padres, c)))
                for c in columnas
            ]
            for estado in modelo.estados(variable)
        ]
        cpd = TabularCPD(
            variable=variable,
            variable_card=2,
            values=valores,
            evidence=list(padres) or None,
            evidence_card=[2] * len(padres) if padres else None,
            state_names={v: list(modelo.estados(v)) for v in (variable, *padres)},
        )
        red.add_cpds(cpd)
    red.check_model()
    return red


class Verificador:
    def __init__(self, modelo):
        self.modelo = modelo
        self.red = construir_red(modelo)
        self.motor = VariableElimination(self.red)

    def consultar(self, consulta, evidencias=None):
        evidencias = validar_consulta(self.modelo, consulta, evidencias)
        if evidencias:
            # Calcular P(e) por eliminación antes de dividir. Esto detecta también
            # evidencia imposible desconectada de la consulta que pgmpy podaría.
            marginal = self.motor.query(variables=list(evidencias), show_progress=False)
            masa = float(marginal.get_value(**evidencias))
            if not math.isfinite(masa) or masa <= 0:
                raise EvidenciaImposible(
                    "La evidencia tiene probabilidad cero; posterior indefinida."
                )
        # La biblioteca multiplica factores y suma las variables eliminadas.
        factor = self.motor.query(
            variables=[consulta], evidence=evidencias, show_progress=False
        )
        resultado = {s: float(factor.get_value(**{consulta: s})) for s in (0, 1)}
        if any(
            not math.isfinite(p) or not 0 <= p <= 1 for p in resultado.values()
        ) or not math.isclose(sum(resultado.values()), 1.0, abs_tol=1e-10):
            raise EvidenciaImposible("No se obtuvo una distribución posterior válida.")
        return resultado


def inferir_eliminacion(modelo, consulta, evidencias=None):
    return Verificador(modelo).consultar(consulta, evidencias)
