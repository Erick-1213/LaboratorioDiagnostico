"""Diagrama clásico: óvalos, flechas y CPD pequeñas junto a cada nodo."""

import math
import tkinter as tk

import customtkinter as ctk
import networkx as nx

from interfaz.componentes import AZUL, GRIS, texto


class GrafoDiagnostico(ctk.CTkFrame):
    ANCHO_BASE = 950
    ALTO_BASE = 560

    def __init__(self, parent, modelo, consulta, evidencias, al_ampliar):
        super().__init__(parent, fg_color="white", corner_radius=18)
        self.modelo = modelo
        self.grafo = nx.DiGraph()
        self.grafo.add_nodes_from(modelo.variables)
        self.grafo.add_edges_from(modelo.aristas)
        self.consulta, self.evidencias = consulta, dict(evidencias)
        self.posiciones, self.cajas = {}, {}
        self._alto_canvas = 320
        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.pack(fill="x", pady=(8, 0))
        ctk.CTkLabel(
            encabezado,
            text="Red bayesiana del motor",
            anchor="w",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#26364A",
        ).pack(side="left", padx=20)
        self.boton_ampliar = ctk.CTkButton(
            encabezado,
            text="Ampliar",
            width=90,
            height=28,
            fg_color="transparent",
            text_color=AZUL,
            hover_color="#F0F3F8",
            command=al_ampliar,
        )
        self.boton_ampliar.pack(side="right", padx=(0, 14))
        texto(self, "Las tablas muestran P(presente = 1).", 11, color=GRIS)
        self.canvas = tk.Canvas(
            self,
            height=self._alto_canvas,
            width=420,
            bg="white",
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill="x", padx=8, pady=(0, 8))
        self.canvas.bind("<Configure>", self.dibujar)
        texto(self, "0 = ausente · 1 = presente · P(0) = 1 − P(1)", 11, color=GRIS)
        texto(
            self,
            "Azul: consulta · Verde: presente · Ámbar: ausente.",
            11,
            color=GRIS,
        )

    def actualizar(self, consulta, evidencias):
        self.consulta, self.evidencias = consulta, dict(evidencias)
        self.dibujar()

    def _color(self, variable):
        if variable == self.consulta:
            return AZUL
        if variable in self.evidencias:
            return "#287351" if self.evidencias[variable] else "#9A6B25"
        return "#252525"

    def _disposicion(self):
        return {
            "A": (145, 80, 210, 78, 264, 48),
            "B": (670, 80, 210, 78, 789, 48),
            "R": (340, 270, 190, 78, 458, 206),
            "V": (145, 475, 210, 78, 265, 435),
            "T": (670, 475, 210, 78, 790, 435),
        }

    def _datos_tabla(self, variable):
        padres = self.modelo.padres(variable)
        columnas = [*padres, f"P({variable}=1)"]
        filas = sorted(
            self.modelo.filas(variable), key=lambda f: tuple(f["padres"]), reverse=True
        )
        return columnas, [
            [*fila["padres"], fila["probabilidades"][1]] for fila in filas
        ]

    def _dibujar_tabla(self, variable, x, y, escala):
        columnas, filas = self._datos_tabla(variable)
        anchos_base = [34] * (len(columnas) - 1) + [114 if len(columnas) == 1 else 112]
        anchos = [a * escala for a in anchos_base]
        alto_fila = 30 * escala
        ancho, alto = sum(anchos), (len(filas) + 1) * alto_fila
        self.canvas.create_rectangle(
            x,
            y,
            x + ancho,
            y + alto,
            fill="white",
            outline="#303030",
            width=1,
        )
        for indice in range(1, len(filas) + 1):
            yy = y + indice * alto_fila
            self.canvas.create_line(
                x,
                yy,
                x + ancho,
                yy,
                fill="#303030" if indice == 1 else "#D0D0D0",
                width=1,
            )
        xx = x
        for ancho_col in anchos[:-1]:
            xx += ancho_col
            self.canvas.create_line(xx, y, xx, y + alto, fill="#303030", width=1)
        for fila_indice, fila in enumerate([columnas, *filas]):
            xx = x
            for col_indice, valor in enumerate(fila):
                etiqueta_celda = (
                    format(valor, ".3f").rstrip("0").rstrip(".")
                    if fila_indice > 0 and col_indice == len(columnas) - 1
                    else str(valor)
                )
                self.canvas.create_text(
                    xx + anchos[col_indice] / 2,
                    y + (fila_indice + 0.5) * alto_fila,
                    text=etiqueta_celda,
                    fill="#222222",
                    font=(
                        "Times New Roman",
                        -max(10, round(17 * escala)),
                        "bold" if fila_indice == 0 else "normal",
                    ),
                )
                xx += anchos[col_indice]

    def _punto_elipse(self, origen, destino, radio_x, radio_y):
        dx, dy = destino[0] - origen[0], destino[1] - origen[1]
        factor = 1 / math.sqrt((dx / radio_x) ** 2 + (dy / radio_y) ** 2)
        return origen[0] + factor * dx, origen[1] + factor * dy

    def dibujar(self, *_):
        ancho = max(self.canvas.winfo_width(), 380)
        escala = ancho / self.ANCHO_BASE
        alto = math.ceil(self.ALTO_BASE * escala)
        if alto != self._alto_canvas:
            self._alto_canvas = alto
            self.canvas.configure(height=alto)
        self.canvas.delete("all")
        self.posiciones.clear()
        self.cajas.clear()
        disposicion = self._disposicion()
        for variable, (x, y, w, h, _, _) in disposicion.items():
            self.posiciones[variable] = (x * escala, y * escala)
            self.cajas[variable] = (
                (x - w / 2) * escala,
                (y - h / 2) * escala,
                (x + w / 2) * escala,
                (y + h / 2) * escala,
            )
        for padre, hijo in self.grafo.edges():
            a, b = self.posiciones[padre], self.posiciones[hijo]
            wa, ha = disposicion[padre][2:4]
            wb, hb = disposicion[hijo][2:4]
            inicio = self._punto_elipse(a, b, wa * escala / 2, ha * escala / 2)
            final = self._punto_elipse(b, a, wb * escala / 2, hb * escala / 2)
            self.canvas.create_line(
                *inicio,
                *final,
                fill="#303030",
                width=1.35,
                arrow=tk.LAST,
                arrowshape=(7, 9, 3),
            )
        for variable, (_, _, _, _, tx, ty) in disposicion.items():
            borde = self._color(variable)
            self.canvas.create_oval(
                *self.cajas[variable],
                fill="white",
                outline=borde,
                width=2 if variable == self.consulta else 1.2,
            )
            nombre = self.modelo.nodo(variable)["nombre"]
            nombre = (
                nombre.replace("Falla de ", "Falla de\n")
                .replace(" excesiva", "\nexcesiva")
                .replace(" anormal", "\nanormal")
            )
            nombre += f" ({variable})" if variable != "T" else f"\n({variable})"
            self.canvas.create_text(
                *self.posiciones[variable],
                text=nombre,
                justify="center",
                fill="#202020",
                font=("Times New Roman", -max(12, round(21 * escala)), "italic"),
            )
            self._dibujar_tabla(variable, tx * escala, ty * escala, escala)
        self.canvas.configure(scrollregion=(0, 0, ancho, alto))

    def mostrar_ampliado(self, ampliado):
        self.boton_ampliar.configure(text="Reducir" if ampliado else "Ampliar")
