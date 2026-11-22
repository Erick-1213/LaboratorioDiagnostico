"""Controles compartidos: lenguaje sencillo y detalles académicos separados."""

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

AZUL = "#345F9C"
MORADO = "#7C3AED"
OSCURO = "#182B49"
GRIS = "#64748B"
VERDE = "#15803D"
ROJO = "#B91C1C"
FONDO = "#F6F8FB"
ESTADOS = {"No sé": None, "No": 0, "Sí": 1}


def texto(parent, contenido, size=14, color=OSCURO, bold=False):
    widget = ctk.CTkLabel(
        parent,
        text=contenido,
        anchor="w",
        justify="left",
        wraplength=700,
        text_color=color,
        font=ctk.CTkFont(size=size, weight="bold" if bold else "normal"),
    )
    widget.pack(fill="x", padx=20, pady=(6, 8))

    def ajustar(evento):
        if widget.winfo_exists():
            widget.configure(wraplength=max(160, evento.width - 44))

    parent.bind("<Configure>", ajustar, add="+")
    return widget


def titulo(parent, nombre, subtitulo):
    texto(parent, nombre, 25, bold=True)
    texto(parent, subtitulo, color=GRIS)


def tarjeta(parent):
    frame = ctk.CTkFrame(
        parent,
        fg_color="white",
        corner_radius=12,
        border_width=1,
        border_color="#E7ECF3",
    )
    frame.pack(fill="x", padx=4, pady=9)
    return frame


def boton(parent, nombre, comando, secondary=False):
    widget = ctk.CTkButton(
        parent,
        text=nombre,
        command=comando,
        height=40,
        fg_color="#EAF0FA" if secondary else AZUL,
        text_color=OSCURO if secondary else "white",
        hover_color="#DAE5F5" if secondary else "#1D4ED8",
        font=ctk.CTkFont(size=13, weight="bold"),
    )
    widget.pack(side="left", padx=(0, 10), pady=8)
    return widget


def fila_botones(parent):
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    frame.pack(fill="x", padx=20, pady=5)
    return frame


def notacion(consulta, evidencias):
    condicion = ", ".join(f"{v}={s}" for v, s in evidencias.items())
    return f"P({consulta} | {condicion})" if condicion else f"P({consulta})"


def tabla(parent, columnas, filas, height=5):
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    frame.pack(fill="x", padx=20, pady=10)
    estilo = ttk.Style()
    estilo.configure(
        "Lab.Treeview",
        rowheight=32,
        font=("Arial", 10),
        background="white",
        fieldbackground="white",
        foreground=OSCURO,
    )
    estilo.configure("Lab.Treeview.Heading", font=("Arial", 10, "bold"))
    tree = ttk.Treeview(
        frame,
        columns=list(range(len(columnas))),
        show="headings",
        height=height,
        style="Lab.Treeview",
    )
    for i, nombre in enumerate(columnas):
        tree.heading(i, text=nombre)
        tree.column(i, width=max(105, len(nombre) * 8), minwidth=85, anchor="center")
    for fila in filas:
        tree.insert("", "end", values=fila)
    tree.grid(row=0, column=0, sticky="nsew")
    horizontal = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    vertical = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(xscrollcommand=horizontal.set, yscrollcommand=vertical.set)
    horizontal.grid(row=1, column=0, sticky="ew")
    vertical.grid(row=0, column=1, sticky="ns")
    frame.columnconfigure(0, weight=1)
    return tree


def grafico_barras(
    parent, series, titulo_grafico="Distribución posterior", porcentaje=True
):
    fig = Figure(figsize=(6.4, 2.35), dpi=100, facecolor="white")
    ax = fig.add_subplot()
    ancho = 0.68 / len(series)
    for i, (nombre, valores) in enumerate(series.items()):
        posiciones = [s - 0.34 + ancho / 2 + i * ancho for s in (0, 1)]
        alturas = [valores[s] * (100 if porcentaje else 1) for s in (0, 1)]
        barras = ax.barh(
            posiciones, alturas, ancho, label=nombre, color=[AZUL, MORADO, VERDE][i % 3]
        )
        ax.bar_label(barras, fmt="%.2f", padding=5, fontsize=10)
    ax.set_yticks([0, 1], ["Ausente · 0", "Presente · 1"])
    ax.set_xlim(0, 115 if porcentaje else 1.15)
    ax.set_xlabel("Probabilidad (%)" if porcentaje else "Probabilidad", color=GRIS)
    ax.set_title(titulo_grafico, loc="left", fontsize=11, color=OSCURO, pad=12)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    if len(series) > 1:
        ax.legend(loc="lower right", frameon=False, fontsize=8)
    fig.tight_layout()
    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="x", padx=20, pady=8)
    parent.grafico_canvas = canvas
    return canvas


class EditorConsulta(ctk.CTkFrame):
    def __init__(
        self,
        parent,
        modelo,
        consulta="A",
        evidencias=None,
        al_cambiar=None,
        acomodar=True,
        integrado=False,
    ):
        super().__init__(
            parent,
            fg_color="transparent" if integrado else "white",
            corner_radius=14,
            border_width=0 if integrado else 1,
            border_color="#E7ECF3",
        )
        if acomodar:
            self.pack(fill="x", padx=4, pady=9)
        self.modelo = modelo
        self.al_cambiar = al_cambiar
        self.nombres = {modelo.nodo(v).get("nombre", v): v for v in modelo.variables}
        self.etiquetas = {v: k for k, v in self.nombres.items()}
        texto(self, "Quiero consultar", 15, bold=True)
        self.consulta = tk.StringVar(value=self.etiquetas[consulta])
        ctk.CTkOptionMenu(
            self,
            variable=self.consulta,
            values=list(self.nombres),
            command=self._cambiar,
            width=290,
            height=38,
            fg_color="#EEF2F8",
            button_color="#EEF2F8",
            button_hover_color="#DFE7F3",
            text_color=OSCURO,
            corner_radius=12,
        ).pack(anchor="w", fill="x", padx=20, pady=(4, 10))
        texto(self, "Lo que observo en el motor", 15, bold=True)
        texto(
            self,
            "Sí: presente · No: ausente · No sé: sin observar",
            12,
            color=GRIS,
        )
        self.estados, self.menus, self.filas = {}, {}, {}
        contenedor = ctk.CTkFrame(self, fg_color="transparent")
        contenedor.pack(fill="x", padx=20, pady=8)
        contenedor.columnconfigure(0, weight=1)
        evidencias = evidencias or {}
        for indice, variable in enumerate(modelo.variables):
            fila = ctk.CTkFrame(contenedor, fg_color="transparent")
            fila.grid(row=indice, column=0, sticky="ew", pady=6)
            ctk.CTkLabel(
                fila,
                text=self.etiquetas[variable],
                anchor="w",
                justify="left",
                wraplength=160,
                width=160,
            ).pack(side="left")
            nombre_estado = next(
                n for n, s in ESTADOS.items() if s == evidencias.get(variable)
            )
            self.estados[variable] = tk.StringVar(value=nombre_estado)
            self.menus[variable] = ctk.CTkSegmentedButton(
                fila,
                values=list(ESTADOS),
                variable=self.estados[variable],
                command=self._cambiar,
                width=160,
                height=34,
                dynamic_resizing=False,
                selected_color="#DCE8FB",
                selected_hover_color="#D0DFF6",
                unselected_color="#F0F3F8",
                unselected_hover_color="#E6ECF5",
                text_color=OSCURO,
                font=ctk.CTkFont(size=11),
            )
            self.menus[variable].pack(side="right", padx=(5, 0))
            self.filas[variable] = fila
        self.formula = texto(self, "", 12, color=GRIS)
        if integrado:
            self.formula.pack_forget()
        self._cambiar()

    def obtener(self):
        consulta = self.nombres[self.consulta.get()]
        evidencias = {
            v: ESTADOS[s.get()]
            for v, s in self.estados.items()
            if v != consulta and ESTADOS[s.get()] is not None
        }
        return consulta, evidencias

    def _cambiar(self, *_):
        consulta = self.nombres[self.consulta.get()]
        for v, menu in self.menus.items():
            if v == consulta:
                self.estados[v].set("No sé")
                self.filas[v].grid_remove()
            else:
                self.filas[v].grid()
            menu.configure(state="disabled" if v == consulta else "normal")
        q, e = self.obtener()
        self.formula.configure(text="Consulta matemática: " + notacion(q, e))
        if self.al_cambiar:
            self.al_cambiar(q, e)

    def establecer(self, consulta, evidencias):
        self.consulta.set(self.etiquetas[consulta])
        for v, s in self.estados.items():
            s.set(next(n for n, valor in ESTADOS.items() if valor == evidencias.get(v)))
        self._cambiar()

    def limpiar(self):
        self.establecer(self.obtener()[0], {})


def mostrar_comparacion(parent, resultado):
    texto(
        parent, notacion(resultado["consulta"], resultado["evidencias"]), 15, bold=True
    )
    filas = []
    for estado in (0, 1):
        enum, dif = resultado["enumeracion"], resultado["diferencias"]
        filas.append(
            (
                "Ausente (0)" if estado == 0 else "Presente (1)",
                f"{enum[estado]:.10f}" if enum is not None else "No disponible",
                f"{resultado['eliminacion'][estado]:.10f}",
                f"{dif[estado]:.2e}" if dif is not None else "—",
            )
        )
    tabla(
        parent,
        ["Estado", "Enumeración", "Eliminación · pgmpy", "Diferencia absoluta"],
        filas,
        2,
    )
    texto(
        parent,
        f"Comparación: {resultado['estado']}. {resultado['detalle']}",
        color=VERDE if resultado["estado"] == "Coinciden" else ROJO,
    )
    texto(
        parent,
        "Coincidencia: diferencia ≤ 1e-8 en ambos estados, antes de redondear.",
        11,
        color=GRIS,
    )
