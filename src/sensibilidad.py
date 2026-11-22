"""Experimentos sobre copias: nunca se escribe el JSON original."""

from src.comparacion import comparar
from src.modelo import ModeloBayesiano
from src.validaciones import ErrorModelo


def modificar_parametro(modelo, variable, estados_padres, probabilidad_uno):
    if type(probabilidad_uno) not in (float, int) or not 0 <= probabilidad_uno <= 1:
        raise ErrorModelo("P(1) debe estar entre 0 y 1.")
    if variable not in modelo.variables:
        raise ErrorModelo("Variable de parámetro desconocida.")
    if not isinstance(estados_padres, (tuple, list)) or any(
        type(s) is not int or s not in (0, 1) for s in estados_padres
    ):
        raise ErrorModelo("Combinación de padres inválida.")
    datos = modelo.exportar()
    for fila in datos["variables"][variable]["tabla"]:
        if fila["padres"] == list(estados_padres):
            fila["probabilidades"] = [1 - probabilidad_uno, probabilidad_uno]
            return ModeloBayesiano(datos)
    raise ErrorModelo("No existe esa combinación de padres.")


class ExperimentoSensibilidad:
    def __init__(self, modelo):
        self.original = modelo
        self.actual = modelo

    def cambiar(self, variable, estados_padres, probabilidad_uno):
        self.actual = modificar_parametro(
            self.actual, variable, estados_padres, probabilidad_uno
        )

    def restaurar(self):
        self.actual = self.original

    def evaluar(self, consulta, evidencias=None):
        antes = comparar(self.original, consulta, evidencias)
        despues = comparar(self.actual, consulta, evidencias)
        return {
            "antes": antes,
            "despues": despues,
            "cambio_pp": {
                s: 100 * (despues["eliminacion"][s] - antes["eliminacion"][s])
                for s in (0, 1)
            },
        }
