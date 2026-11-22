"""Interfaz común: datos JSON validados, padres ordenados y probabilidades locales."""

import json
from copy import deepcopy
from itertools import product
from pathlib import Path

import networkx as nx

from src.validaciones import ErrorModelo, validar_distribucion

RAIZ = Path(__file__).resolve().parents[1]
RUTA_MODELO = RAIZ / "datos" / "red_bayesiana.json"
RUTA_CASOS = RAIZ / "datos" / "casos_prueba.json"


class ModeloBayesiano:
    """Cada fila guarda estados de padres en el orden de `padres`, y P(0), P(1).

    Las copias defensivas evitan modificar un modelo ya validado. La topología
    se obtiene de los padres; no existe una segunda lista de aristas divergente.
    """

    def __init__(self, datos):
        self._datos = deepcopy(datos)
        self._validar()

    @classmethod
    def cargar(cls, ruta=RUTA_MODELO):
        with Path(ruta).open(encoding="utf-8") as archivo:
            return cls(json.load(archivo))

    def _validar(self):
        if not isinstance(self._datos, dict):
            raise ErrorModelo("El documento JSON debe ser un objeto.")
        nodos = self._datos.get("variables")
        if not isinstance(nodos, dict) or not nodos:
            raise ErrorModelo("Se requiere un diccionario no vacío de variables.")
        grafo = nx.DiGraph()
        grafo.add_nodes_from(nodos)
        for variable, nodo in nodos.items():
            if (
                not isinstance(variable, str)
                or not variable
                or not isinstance(nodo, dict)
            ):
                raise ErrorModelo(
                    "Cada nodo debe tener un identificador y una definición."
                )
            estados = nodo.get("estados")
            if estados != [0, 1] or any(type(e) is not int for e in estados):
                raise ErrorModelo(
                    f"{variable}: los únicos estados permitidos son [0, 1]."
                )
            padres = nodo.get("padres")
            if not isinstance(padres, list) or any(
                not isinstance(p, str) for p in padres
            ):
                raise ErrorModelo(f"{variable}: padres debe ser una lista de nombres.")
            if len(padres) > 2 or len(set(padres)) != len(padres):
                raise ErrorModelo(f"{variable}: máximo dos padres, sin duplicados.")
            if any(p not in nodos or p == variable for p in padres):
                raise ErrorModelo(f"{variable}: dependencia inválida.")
            grafo.add_edges_from((p, variable) for p in padres)
            tabla = nodo.get("tabla")
            if not isinstance(tabla, list):
                raise ErrorModelo(f"{variable}: falta su tabla.")
            combinaciones = set()
            for fila in tabla:
                if not isinstance(fila, dict):
                    raise ErrorModelo(f"{variable}: fila inválida.")
                claves = fila.get("padres")
                if (
                    not isinstance(claves, list)
                    or len(claves) != len(padres)
                    or any(type(e) is not int or e not in (0, 1) for e in claves)
                ):
                    raise ErrorModelo(f"{variable}: asignación de padres inválida.")
                clave = tuple(claves)
                if clave in combinaciones:
                    raise ErrorModelo(f"{variable}: fila duplicada.")
                combinaciones.add(clave)
                validar_distribucion(fila.get("probabilidades"))
            if combinaciones != set(product((0, 1), repeat=len(padres))):
                raise ErrorModelo(f"{variable}: faltan combinaciones de padres.")
        if not nx.is_directed_acyclic_graph(grafo):
            raise ErrorModelo("La red contiene un ciclo.")
        self._orden = tuple(nx.topological_sort(grafo))
        self._aristas = tuple(grafo.edges())

    @property
    def variables(self):
        return tuple(self._datos["variables"])

    @property
    def orden_topologico(self):
        return self._orden

    @property
    def aristas(self):
        return self._aristas

    def exportar(self):
        return deepcopy(self._datos)

    def nodo(self, variable):
        return deepcopy(self._datos["variables"][variable])

    def padres(self, variable):
        return tuple(self._datos["variables"][variable]["padres"])

    def estados(self, variable):
        return tuple(self._datos["variables"][variable]["estados"])

    def filas(self, variable):
        return self.nodo(variable)["tabla"]

    def probabilidad(self, variable, estado, asignacion):
        """Devuelve P(variable=estado | padres) para una asignación conocida.

        Este acceso local no marginaliza, no normaliza ni resuelve consultas.
        """
        if type(estado) is not int or estado not in self.estados(variable):
            raise ErrorModelo("Estado local inválido.")
        clave = []
        for padre in self.padres(variable):
            valor = asignacion[padre]
            if type(valor) is not int or valor not in (0, 1):
                raise ErrorModelo("Estado de un padre inválido.")
            clave.append(valor)
        for fila in self._datos["variables"][variable]["tabla"]:
            if fila["padres"] == clave:
                return fila["probabilidades"][estado]
        raise ErrorModelo("Combinación de padres inexistente.")


def cargar_casos(ruta=RUTA_CASOS):
    with Path(ruta).open(encoding="utf-8") as archivo:
        return json.load(archivo)
