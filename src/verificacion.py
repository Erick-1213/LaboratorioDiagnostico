from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination
from pgmpy.models import DiscreteBayesianNetwork

from src.validaciones import EvidenciaImposible, validar_consulta


def construir_red(modelo):
    red = DiscreteBayesianNetwork()
    red.add_nodes_from(modelo.variables)
    red.add_edges_from(modelo.aristas)

    for variable in modelo.variables:
        padres = modelo.padres(variable)
        # pgmpy espera las columnas en orden 00, 01, 10, 11.
        filas = sorted(modelo.filas(variable), key=lambda fila: fila["padres"])
        valores = [[], []]
        for fila in filas:
            valores[0].append(fila["probabilidades"][0])
            valores[1].append(fila["probabilidades"][1])
        cpd = TabularCPD(
            variable=variable,
            variable_card=2,
            values=valores,
            evidence=list(padres) or None,
            evidence_card=[2] * len(padres) if padres else None,
            state_names={v: [0, 1] for v in (variable, *padres)},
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
            # Comprobar P(e) antes de calcular P(X|e); no se puede dividir por cero.
            marginal = self.motor.query(variables=list(evidencias), show_progress=False)
            if float(marginal.get_value(**evidencias)) == 0:
                raise EvidenciaImposible("La evidencia tiene probabilidad cero.")

        resultado = self.motor.query(
            variables=[consulta], evidence=evidencias, show_progress=False
        )
        return {
            0: float(resultado.get_value(**{consulta: 0})),
            1: float(resultado.get_value(**{consulta: 1})),
        }


def inferir_eliminacion(modelo, consulta, evidencias=None):
    return Verificador(modelo).consultar(consulta, evidencias)
