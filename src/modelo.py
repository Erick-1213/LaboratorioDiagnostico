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
    def __init__(self, datos):
        self.datos = deepcopy(datos)
        self.variables = tuple(self.datos["variables"])
        self._validar()

    @classmethod
    def cargar(cls, ruta=RUTA_MODELO):
        with open(ruta, encoding="utf-8") as archivo:
            return cls(json.load(archivo))

    def _validar(self):
        grafo = nx.DiGraph()
        grafo.add_nodes_from(self.variables)

        for variable in self.variables:
            nodo = self.datos["variables"][variable]
            padres = nodo["padres"]
            if nodo["estados"] != [0, 1]:
                raise ErrorModelo("Los estados de cada variable deben ser 0 y 1.")
            if len(padres) > 2 or len(set(padres)) != len(padres):
                raise ErrorModelo("Un nodo admite hasta dos padres diferentes.")
            if any(p not in self.variables or p == variable for p in padres):
                raise ErrorModelo("La red contiene una dependencia inválida.")
            grafo.add_edges_from((p, variable) for p in padres)

            # Debe existir una fila por cada combinación de estados de los padres.
            esperadas = set(product((0, 1), repeat=len(padres)))
            recibidas = [tuple(fila["padres"]) for fila in nodo["tabla"]]
            if set(recibidas) != esperadas or len(recibidas) != len(esperadas):
                raise ErrorModelo(f"La tabla de {variable} tiene filas incorrectas.")
            for fila in nodo["tabla"]:
                validar_distribucion(fila["probabilidades"])

        if not nx.is_directed_acyclic_graph(grafo):
            raise ErrorModelo("La red contiene un ciclo.")
        self.orden_topologico = tuple(nx.topological_sort(grafo))
        self.aristas = tuple(grafo.edges())

    def exportar(self):
        # La sensibilidad trabaja con una copia para conservar el modelo original.
        return deepcopy(self.datos)

    def nodo(self, variable):
        return deepcopy(self.datos["variables"][variable])

    def padres(self, variable):
        return tuple(self.datos["variables"][variable]["padres"])

    def estados(self, variable):
        return tuple(self.datos["variables"][variable]["estados"])

    def filas(self, variable):
        return self.nodo(variable)["tabla"]

    def probabilidad(self, variable, estado, asignacion):
        valores_padres = [asignacion[p] for p in self.padres(variable)]
        for fila in self.datos["variables"][variable]["tabla"]:
            if fila["padres"] == valores_padres:
                return fila["probabilidades"][estado]
        raise ErrorModelo("No existe esa combinación de padres.")


def cargar_casos(ruta=RUTA_CASOS):
    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)
