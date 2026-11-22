"""Consulta principal y grafo sincronizado, sin navegación por secciones."""

import customtkinter as ctk

from src.comparacion import comparar
from interfaz.componentes import (
    AZUL,
    FONDO,
    GRIS,
    ROJO,
    VERDE,
    EditorConsulta,
    boton,
    fila_botones,
    grafico_barras,
    mostrar_comparacion,
    texto,
)
from interfaz.tablas_probabilidad import mostrar_tabla_nodo
from interfaz.visualizacion_red import GrafoDiagnostico


class PantallaDiagnostico(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        self.app = app
        self.resultado = None
        self.detalles_visibles = False
        self.ventana_nodo = None
        texto(self, "¿Qué señales presenta el motor?", 28, bold=True)
        texto(
            self,
            "Marca lo que observas y consulta una posible falla. A su lado puedes ver cómo se conectan las variables.",
            13,
            color=GRIS,
        )

        columnas = ctk.CTkFrame(self, fg_color="transparent")
        columnas.pack(fill="both", expand=True, pady=(14, 4))
        columnas.columnconfigure(0, weight=1, minsize=480, uniform="panel")
        columnas.columnconfigure(1, weight=1, minsize=420, uniform="panel")
        self.panel_consulta = ctk.CTkFrame(columnas, fg_color="white", corner_radius=18)
        self.panel_consulta.grid(row=0, column=0, sticky="new", padx=(0, 18))
        self.editor = EditorConsulta(
            self.panel_consulta,
            app.modelo,
            app.consulta,
            app.evidencias,
            self.actualizar,
            integrado=True,
        )
        acciones = fila_botones(self.panel_consulta)
        self.boton_calcular = boton(acciones, "Calcular probabilidad", self.calcular)
        self.boton_limpiar = boton(acciones, "Limpiar", self.limpiar, True)
        self.salida = ctk.CTkFrame(self.panel_consulta, fg_color="transparent")
        self.salida.pack(fill="x", pady=(2, 12))

        self.panel_red = ctk.CTkFrame(columnas, fg_color="transparent")
        self.panel_red.grid(row=0, column=1, sticky="new")
        self.grafo = GrafoDiagnostico(
            self.panel_red, app.modelo, app.consulta, app.evidencias, self.mostrar_nodo
        )
        self.grafo.pack(fill="x")
        nota = ctk.CTkFrame(self.panel_red, fg_color="#EDF2FA", corner_radius=14)
        nota.pack(fill="x", pady=(16, 0))
        texto(nota, "Un síntoma puede tener varias causas", 14, bold=True)
        texto(
            nota,
            "El ruido puede deberse al rodamiento, a la ventilación o a ambos. Por eso el resultado es una probabilidad.",
            12,
            color=GRIS,
        )
        self.mostrar_espera()
        texto(
            self,
            "EPN · Modelo académico con probabilidades simuladas. No representa un diagnóstico definitivo.",
            11,
            color=GRIS,
        )

    def mostrar_espera(self):
        for widget in self.salida.winfo_children():
            widget.destroy()
        self.detalles_visibles = False
        texto(self.salida, "El resultado aparecerá aquí.", 13, color=GRIS)
        self.boton_ejemplo = ctk.CTkButton(
            self.salida,
            text="Probar un ejemplo: el motor hace ruido →",
            command=self.ejemplo,
            fg_color="transparent",
            hover_color="#F2F5FA",
            text_color=AZUL,
            anchor="w",
            height=30,
        )
        self.boton_ejemplo.pack(anchor="w", padx=14, pady=(0, 4))

    def actualizar(self, consulta, evidencias):
        self.app.consulta, self.app.evidencias = consulta, dict(evidencias)
        self.resultado = None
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
        for widget in self.salida.winfo_children():
            widget.destroy()
        self.resultado = None
        self.detalles_visibles = False
        q, e = self.editor.obtener()
        self.app.consulta, self.app.evidencias = q, dict(e)
        self.grafo.actualizar(q, e)
        try:
            resultado = comparar(self.app.modelo, q, e)
            self.resultado = resultado
            p = resultado["eliminacion"]
            separador = ctk.CTkFrame(self.salida, fg_color="#EDF0F5", height=1)
            separador.pack(fill="x", padx=20, pady=(2, 14))
            texto(self.salida, self.app.modelo.nodo(q)["nombre"], 16, bold=True)
            resumen = ctk.CTkFrame(self.salida, fg_color="transparent")
            resumen.pack(fill="x", padx=20, pady=(0, 8))
            resumen.columnconfigure((0, 1), weight=1)
            for estado, etiqueta, color in (
                (1, "Presente", AZUL),
                (0, "Ausente", GRIS),
            ):
                columna = 0 if estado else 1
                ctk.CTkLabel(
                    resumen,
                    text=f"{p[estado]:.2%}",
                    text_color=color,
                    anchor="w",
                    font=ctk.CTkFont(size=31, weight="bold"),
                ).grid(row=0, column=columna, sticky="w")
                ctk.CTkLabel(
                    resumen,
                    text=etiqueta,
                    text_color=GRIS,
                    anchor="w",
                    font=ctk.CTkFont(size=12),
                ).grid(row=1, column=columna, sticky="w")
                barra = ctk.CTkProgressBar(
                    resumen,
                    height=7,
                    progress_color=color,
                    fg_color="#EDF1F6",
                    corner_radius=4,
                )
                barra.grid(
                    row=2, column=columna, sticky="ew", padx=(0, 18), pady=(8, 4)
                )
                barra.set(p[estado])
            if resultado["estado"] == "Coinciden":
                texto(self.salida, "✓ Los dos métodos coinciden", 11, color=VERDE)
            else:
                texto(
                    self.salida,
                    f"Comparación: {resultado['estado']}. {resultado['detalle']}",
                    12,
                    color=ROJO,
                )
            if not e:
                texto(
                    self.salida,
                    "Sin observaciones: se muestra la probabilidad previa.",
                    11,
                    color=GRIS,
                )
            self.boton_detalle = ctk.CTkButton(
                self.salida,
                text="Ver cálculo y comparación ↓",
                command=self.alternar_detalle,
                fg_color="transparent",
                hover_color="#F2F5FA",
                text_color=AZUL,
                anchor="w",
                height=30,
            )
            self.boton_detalle.pack(anchor="w", padx=14, pady=(2, 4))
            self.detalle = ctk.CTkFrame(self.salida, fg_color="transparent")
        except Exception as error:
            texto(self.salida, "No se pudo calcular", 17, color=ROJO, bold=True)
            texto(self.salida, str(error), color=ROJO)

    def alternar_detalle(self):
        self.detalles_visibles = not self.detalles_visibles
        if self.detalles_visibles:
            if not self.detalle.winfo_children():
                mostrar_comparacion(self.detalle, self.resultado)
                grafico_barras(
                    self.detalle,
                    (
                        {
                            "Enumeración": self.resultado["enumeracion"],
                            "Eliminación": self.resultado["eliminacion"],
                        }
                        if self.resultado["enumeracion"] is not None
                        else {"Eliminación": self.resultado["eliminacion"]}
                    ),
                )
                ocultas = [
                    self.app.modelo.nodo(v)["nombre"] for v in self.resultado["ocultas"]
                ]
                texto(
                    self.detalle,
                    "Variables no observadas: "
                    + (", ".join(ocultas) or "ninguna")
                    + ".",
                    12,
                    color=GRIS,
                )
                texto(
                    self.detalle,
                    "Se suman sus posibilidades y se normaliza el resultado para que ambos estados sumen uno.",
                    12,
                    color=GRIS,
                )
            self.detalle.pack(fill="x", pady=4)
        else:
            self.detalle.pack_forget()
        self.boton_detalle.configure(
            text=(
                "Ocultar cálculo ↑"
                if self.detalles_visibles
                else "Ver cálculo y comparación ↓"
            )
        )

    def mostrar_nodo(self, variable):
        if self.ventana_nodo and self.ventana_nodo.winfo_exists():
            self.ventana_nodo.destroy()
        ventana = ctk.CTkToplevel(self.app)
        self.ventana_nodo = ventana
        ventana.title(self.app.modelo.nodo(variable)["nombre"] + " · Probabilidades")
        ventana.geometry("660x460")
        ventana.minsize(580, 420)
        ventana.configure(fg_color=FONDO)
        contenido = ctk.CTkScrollableFrame(ventana, fg_color="white", corner_radius=14)
        contenido.pack(fill="both", expand=True, padx=16, pady=16)
        mostrar_tabla_nodo(contenido, self.app.modelo, variable)
        return ventana
