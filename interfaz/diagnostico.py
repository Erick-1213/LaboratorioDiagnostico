"""Consulta, red protegida y resultados en una sola vista."""

import customtkinter as ctk

from src.comparacion import comparar
from interfaz.componentes import (
    PRIMARIO, SECUNDARIO, TINTA, SUAVE, EXITO, ERROR, EditorConsulta,
    boton, fila_botones, fuente, grafico_barras, mostrar_comparacion,
    notacion, texto_ui as texto,
)
from interfaz.visualizacion_red import GrafoDiagnostico


class PantallaDiagnostico(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        self.app = app
        self.resultado = None
        self.detalles_visibles = False
        self.grafo_ampliado = False
        texto(self, "Diagnóstico del motor", 28, bold=True)

        self.columnas = ctk.CTkFrame(self, fg_color="transparent")
        self.columnas.pack(fill="x", pady=(8, 12))
        self.columnas.columnconfigure(0, weight=55, minsize=510)
        self.columnas.columnconfigure(1, weight=45, minsize=440)
        self.panel_consulta = ctk.CTkFrame(self.columnas, fg_color="white", corner_radius=14)
        self.panel_consulta.grid(row=0, column=0, sticky="new", padx=(0, 16))
        self.editor = EditorConsulta(
            self.panel_consulta, app.modelo, app.consulta, app.evidencias,
            self.actualizar, integrado=True,
        )
        acciones = fila_botones(self.panel_consulta)
        self.boton_calcular = boton(acciones, "Calcular diagnóstico", self.calcular)
        self.boton_limpiar = boton(acciones, "Limpiar", self.limpiar, True)

        self.panel_red = ctk.CTkFrame(self.columnas, fg_color="transparent")
        self.panel_red.grid(row=0, column=1, sticky="new")
        # El escalado y la representación pertenecen al módulo protegido.
        self.grafo = GrafoDiagnostico(
            self.panel_red, app.modelo, app.consulta, app.evidencias, self.alternar_grafo,
        )
        self.grafo.pack(fill="x")

        self.salida = ctk.CTkFrame(self, fg_color="white", corner_radius=14)
        self.salida.pack(fill="x", pady=(0, 8))
        self.mostrar_espera()

    def mostrar_espera(self):
        for widget in self.salida.winfo_children():
            widget.destroy()
        self.detalles_visibles = False
        self.resultado = None
        encabezado = ctk.CTkFrame(self.salida, fg_color="transparent")
        encabezado.pack(fill="x", padx=20, pady=(10, 4))
        ctk.CTkLabel(encabezado, text="Resultados", font=fuente(21, True),
                     text_color=TINTA).pack(side="left")
        ctk.CTkLabel(encabezado, text="Sin calcular", font=fuente(14),
                     text_color=SECUNDARIO).pack(side="right")
        self._probabilidades({0: None, 1: None})

    def _probabilidades(self, probabilidades):
        resumen = ctk.CTkFrame(self.salida, fg_color="transparent")
        resumen.pack(fill="x", padx=20, pady=(0, 12))
        resumen.columnconfigure((0, 1), weight=1, uniform="probabilidad")
        for columna, estado, nombre, color in (
            (0, 1, "Presente · estado verdadero (1)", PRIMARIO),
            (1, 0, "Ausente · estado falso (0)", "#657C91"),
        ):
            p = probabilidades[estado]
            ctk.CTkLabel(resumen, text=nombre, text_color=SECUNDARIO,
                         font=fuente(14), anchor="w").grid(
                row=0, column=columna, sticky="ew", padx=(0, 24))
            ctk.CTkLabel(resumen, text="—" if p is None else f"{p * 100:.2f} %",
                         text_color=color, font=fuente(36, True), anchor="w").grid(
                row=1, column=columna, sticky="ew", padx=(0, 24))
            barra = ctk.CTkProgressBar(resumen, height=9, corner_radius=4,
                                       fg_color=SUAVE, progress_color=color)
            barra.grid(row=2, column=columna, sticky="ew", padx=(0, 24), pady=(4, 0))
            barra.set(0 if p is None else p)

    def actualizar(self, consulta, evidencias):
        self.app.consulta, self.app.evidencias = consulta, dict(evidencias)
        if hasattr(self, "grafo"):
            self.grafo.actualizar(consulta, evidencias)
        if hasattr(self, "salida"):
            self.mostrar_espera()

    def ejemplo(self):
        self.editor.establecer("A", {"R": 1})
        self.calcular()

    def limpiar(self):
        self.editor.limpiar()

    def calcular(self):
        self.mostrar_espera()
        q, e = self.editor.obtener()
        self.app.consulta, self.app.evidencias = q, dict(e)
        self.grafo.actualizar(q, e)
        try:
            resultado = comparar(self.app.modelo, q, e)
            self.resultado = resultado
            for widget in self.salida.winfo_children():
                widget.destroy()
            encabezado = ctk.CTkFrame(self.salida, fg_color="transparent")
            encabezado.pack(fill="x", padx=20, pady=(10, 2))
            ctk.CTkLabel(encabezado, text=self.app.modelo.nodo(q)["nombre"],
                         text_color=TINTA, font=fuente(21, True)).pack(side="left")
            ctk.CTkLabel(encabezado, text=notacion(q, e), text_color=SECUNDARIO,
                         font=fuente(14)).pack(side="right")
            self._probabilidades(resultado["eliminacion"])
            pie = ctk.CTkFrame(self.salida, fg_color="transparent")
            pie.pack(fill="x", padx=20, pady=(0, 10))
            coincide = resultado["estado"] == "Coinciden"
            ctk.CTkLabel(pie, text="✓ Ambos algoritmos coinciden" if coincide
                         else "Comparación: " + resultado["estado"],
                         text_color=EXITO if coincide else ERROR,
                         font=fuente(15, True)).pack(side="left")
            self.boton_detalle = boton(pie, "Ver inferencia y comparación", self.alternar_detalle, True)
            self.boton_detalle.pack_configure(side="right", pady=0, padx=0)
            self.detalle = ctk.CTkFrame(self.salida, fg_color="transparent")
            if not e:
                texto(self.salida, "Sin evidencias: distribución previa.", 14, color=SECUNDARIO)
        except Exception as error:
            self.resultado = None
            for widget in self.salida.winfo_children():
                widget.destroy()
            texto(self.salida, "No se pudo calcular el diagnóstico", 20, color=ERROR, bold=True)
            texto(self.salida, f"Revisa la consulta y las evidencias. {error}", color=ERROR)
        self.app.ver_resultado(self.salida)

    def alternar_detalle(self):
        if self.resultado is None:
            return
        self.detalles_visibles = not self.detalles_visibles
        if self.detalles_visibles:
            if not self.detalle.winfo_children():
                mostrar_comparacion(self.detalle, self.resultado)
                grafico_barras(self.detalle, {
                    "Enumeración": self.resultado["enumeracion"],
                    "Eliminación": self.resultado["eliminacion"],
                })
                ocultas = [self.app.modelo.nodo(v)["nombre"] for v in self.resultado["ocultas"]]
                texto(self.detalle, "Variables no observadas: " + (", ".join(ocultas) or "ninguna"),
                      14, color=SECUNDARIO)
                texto(self.detalle, "La enumeración suma las asignaciones no observadas y normaliza ambos estados. "
                      "La eliminación de variables verifica la distribución de forma independiente con pgmpy.",
                      14, color=SECUNDARIO)
            self.detalle.pack(fill="x", pady=(0, 10))
            self.app.ver_resultado(self.detalle)
        else:
            self.detalle.pack_forget()
        self.boton_detalle.configure(text="Ocultar detalles" if self.detalles_visibles
                                     else "Ver inferencia y comparación")

    def alternar_grafo(self):
        self.grafo_ampliado = not self.grafo_ampliado
        if self.grafo_ampliado:
            self.panel_consulta.grid_remove()
            self.panel_red.grid_configure(column=0, columnspan=2)
        else:
            self.panel_red.grid_configure(column=1, columnspan=1)
            self.panel_consulta.grid()
        self.grafo.mostrar_ampliado(self.grafo_ampliado)
