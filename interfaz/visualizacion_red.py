"""Grafo interactivo del diagnóstico, dispuesto por generaciones del DAG."""

import tkinter as tk

import customtkinter as ctk
import networkx as nx

from interfaz.componentes import AZUL, GRIS, OSCURO, texto


class GrafoDiagnostico(ctk.CTkFrame):
    def __init__(self, parent, modelo, consulta, evidencias, al_seleccionar=None):
        super().__init__(parent, fg_color="white", corner_radius=18)
        self.modelo = modelo
        self.grafo = nx.DiGraph()
        self.grafo.add_nodes_from(modelo.variables)
        self.grafo.add_edges_from(modelo.aristas)
        self.capas = [list(capa) for capa in nx.topological_generations(self.grafo)]
        self.consulta = consulta
        self.evidencias = dict(evidencias)
        self.al_seleccionar = al_seleccionar
        self.posiciones, self.cajas, self.etiquetas_estado = {}, {}, {}
        self.seleccionado = None
        texto(self, "Cómo se relacionan", 20, bold=True)
        texto(self, "Las causas están arriba; los síntomas, debajo.", 12, color=GRIS)
        self.canvas = tk.Canvas(
            self, height=350, width=420, bg="white", highlightthickness=0, bd=0
        )
        self.canvas.pack(fill="x", expand=True, padx=12, pady=(0, 4))
        self.canvas.bind("<Configure>", self.dibujar)
        texto(self, "Azul: consulta · Verde: presente · Ámbar: ausente", 11, color=GRIS)
        texto(self, "Selecciona un nodo para ver sus probabilidades.", 11, color=GRIS)

    def actualizar(self, consulta, evidencias):
        self.consulta = consulta
        self.evidencias = dict(evidencias)
        self.dibujar()

    def _estilo(self, variable):
        if variable == self.consulta:
            return "#EEF3FF", "#698BC7", AZUL, "Consulta"
        if variable in self.evidencias:
            if self.evidencias[variable] == 1:
                return "#EDF8F2", "#88B59F", "#287351", "Presente"
            return "#FFF7EC", "#D1B482", "#9A6B25", "Ausente"
        return "#F8FAFD", "#DCE4EE", GRIS, "Sin observar"

    def _redondeado(self, x1, y1, x2, y2, radio, **kwargs):
        puntos = [
            x1 + radio,
            y1,
            x2 - radio,
            y1,
            x2,
            y1,
            x2,
            y1 + radio,
            x2,
            y2 - radio,
            x2,
            y2,
            x2 - radio,
            y2,
            x1 + radio,
            y2,
            x1,
            y2,
            x1,
            y2 - radio,
            x1,
            y1 + radio,
            x1,
            y1,
        ]
        return self.canvas.create_polygon(puntos, smooth=True, splinesteps=24, **kwargs)

    def dibujar(self, *_):
        self.canvas.delete("all")
        ancho = max(self.canvas.winfo_width(), 380)
        alto = 350
        self.posiciones.clear()
        self.cajas.clear()
        for nivel, capa in enumerate(self.capas):
            y = 100 + nivel * 190 / max(1, len(self.capas) - 1)
            ancho_nodo = min(176 if nivel == 0 else 145, (ancho - 36) / len(capa) - 12)
            for indice, variable in enumerate(capa):
                # Los nodos raíz son siempre la primera fila, nunca los síntomas.
                x = ancho * (indice + 0.5) / len(capa)
                self.posiciones[variable] = (x, y)
                self.cajas[variable] = (
                    x - ancho_nodo / 2,
                    y - 46,
                    x + ancho_nodo / 2,
                    y + 46,
                )
        self.canvas.create_text(
            12,
            16,
            text="POSIBLES CAUSAS",
            anchor="w",
            fill=GRIS,
            font=("Arial", 9, "bold"),
        )
        self.canvas.create_text(
            12, 215, text="SÍNTOMAS", anchor="w", fill=GRIS, font=("Arial", 9, "bold")
        )
        for padre, hijo in self.grafo.edges():
            x1, y1 = self.posiciones[padre]
            x2, y2 = self.posiciones[hijo]
            inicio, final = y1 + 48, y2 - 50
            medio = (inicio + final) / 2
            self.canvas.create_line(
                x1,
                inicio,
                x1,
                medio,
                x2,
                medio,
                x2,
                final,
                smooth=True,
                splinesteps=24,
                fill="#ADBCCD",
                width=1.8,
                arrow=tk.LAST,
                arrowshape=(8, 10, 4),
            )
        for variable in self.grafo.nodes():
            x1, y1, x2, y2 = self.cajas[variable]
            x, y = self.posiciones[variable]
            fondo, borde, tinta, estado = self._estilo(variable)
            self.etiquetas_estado[variable] = estado
            etiqueta = "nodo_" + variable
            self._redondeado(
                x1,
                y1,
                x2,
                y2,
                16,
                fill=fondo,
                outline=borde,
                width=2 if variable == self.consulta else 1,
                tags=(etiqueta,),
            )
            self.canvas.create_text(
                x1 + 14,
                y1 + 16,
                text=variable,
                anchor="w",
                fill=tinta,
                font=("Arial", 9, "bold"),
                tags=(etiqueta,),
            )
            self.canvas.create_text(
                x,
                y - 3,
                text=self.modelo.nodo(variable)["nombre"],
                width=x2 - x1 - 18,
                fill=OSCURO,
                justify="center",
                font=("Arial", 10, "bold"),
                tags=(etiqueta,),
            )
            self.canvas.create_text(
                x, y2 - 16, text=estado, fill=tinta, font=("Arial", 9), tags=(etiqueta,)
            )
            self.canvas.tag_bind(
                etiqueta, "<Button-1>", lambda evento, v=variable: self.seleccionar(v)
            )
            self.canvas.tag_bind(
                etiqueta,
                "<Enter>",
                lambda evento: self.canvas.configure(cursor="hand2"),
            )
            self.canvas.tag_bind(
                etiqueta, "<Leave>", lambda evento: self.canvas.configure(cursor="")
            )
        self.canvas.configure(scrollregion=(0, 0, ancho, alto))

    def seleccionar(self, variable):
        if variable not in self.grafo:
            raise ValueError("Nodo desconocido.")
        self.seleccionado = variable
        if self.al_seleccionar:
            self.al_seleccionar(variable)
