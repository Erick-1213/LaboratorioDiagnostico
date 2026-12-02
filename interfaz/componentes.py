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
FONDO = "#F7F8F6"
# Los colores y el helper `texto` anteriores son parte del contrato del grafo.
# La interfaz renovada utiliza su propia paleta, sin alterar ese contrato.
PRIMARIO = "#263B32"
TINTA = "#263B32"
SECUNDARIO = "#536159"
SUAVE = "#EAF0E7"
BORDE = "#DCE3D9"
EXITO = "#276444"
ERROR = "#A13434"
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


def fuente(size=16, bold=False):
    return ctk.CTkFont(family="Segoe UI", size=size, weight="bold" if bold else "normal")


def texto_ui(parent, contenido, size=16, color=TINTA, bold=False):
    widget = ctk.CTkLabel(
        parent, text=contenido, anchor="w", justify="left", wraplength=900,
        text_color=color, font=fuente(size, bold),
    )
    widget.pack(fill="x", padx=20, pady=(4, 6))

    def ajustar(evento):
        if widget.winfo_exists():
            widget.configure(wraplength=max(120, evento.width - 44))

    parent.bind("<Configure>", ajustar, add="+")
    return widget


def titulo(parent, nombre, subtitulo=""):
    texto_ui(parent, nombre, 26, bold=True)
    if subtitulo:
        texto_ui(parent, subtitulo, 14, color=SECUNDARIO)


def tarjeta(parent):
    frame = ctk.CTkFrame(
        parent,
        fg_color="white",
        corner_radius=14,
        border_width=0,
        border_color=BORDE,
    )
    frame.pack(fill="x", padx=4, pady=9)
    return frame


def boton(parent, nombre, comando, secondary=False):
    widget = ctk.CTkButton(
        parent,
        text=nombre,
        command=comando,
        height=42,
        corner_radius=9,
        fg_color=SUAVE if secondary else PRIMARIO,
        text_color=TINTA if secondary else "white",
        hover_color="#DDE6D9" if secondary else "#3D5748",
        font=fuente(16, True),
    )
    widget.pack(side="left", padx=(0, 10), pady=5)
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
        rowheight=38,
        font=("Segoe UI", -15),
        background="white",
        fieldbackground="white",
        foreground=TINTA,
        borderwidth=0,
    )
    estilo.configure("Lab.Treeview.Heading", font=("Segoe UI", -15, "bold"))
    estilo.map("Lab.Treeview", background=[("selected", PRIMARIO)],
               foreground=[("selected", "white")])
    tree = ttk.Treeview(
        frame,
        columns=list(range(len(columnas))),
        show="headings",
        height=height,
        style="Lab.Treeview",
    )
    for i, nombre in enumerate(columnas):
        tree.heading(i, text=nombre)
        tree.column(i, width=max(140, len(nombre) * 8 + 24),
                    minwidth=120, anchor="w" if i == 0 else "center")
    tree.tag_configure("par", background="#F3F6F1")
    for indice, fila in enumerate(filas):
        tree.insert("", "end", values=fila, tags=("par",) if indice % 2 == 0 else ())
    tree.grid(row=0, column=0, sticky="nsew")
    horizontal = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    vertical = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(xscrollcommand=horizontal.set, yscrollcommand=vertical.set)
    def mostrar_scroll(barra, orientacion):
        def actualizar(inicio, fin):
            barra.set(inicio, fin)
            if float(inicio) <= 0 and float(fin) >= 1:
                barra.grid_remove()
            else:
                barra.grid(row=1 if orientacion == "x" else 0,
                           column=0 if orientacion == "x" else 1,
                           sticky="ew" if orientacion == "x" else "ns")
        return actualizar
    tree.configure(xscrollcommand=mostrar_scroll(horizontal, "x"),
                   yscrollcommand=mostrar_scroll(vertical, "y"))
    frame.columnconfigure(0, weight=1)
    return tree


def grafico_barras(
    parent, series, titulo_grafico="Distribución posterior", porcentaje=True
):
    fig = Figure(figsize=(8, 2.8), dpi=100, facecolor="white")
    ax = fig.add_subplot()
    ancho = 0.68 / len(series)
    for i, (nombre, valores) in enumerate(series.items()):
        posiciones = [s - 0.34 + ancho / 2 + i * ancho for s in (0, 1)]
        alturas = [valores[s] * (100 if porcentaje else 1) for s in (0, 1)]
        barras = ax.barh(
            posiciones, alturas, ancho, label=nombre,
            color=[PRIMARIO, "#657C91", "#79866C"][i % 3]
        )
        ax.bar_label(barras, fmt="%.2f", padding=5, fontsize=11)
    ax.set_yticks([0, 1], ["Ausente · 0", "Presente · 1"])
    ax.set_xlim(0, 115 if porcentaje else 1.15)
    ax.set_xlabel("Probabilidad (%)" if porcentaje else "Probabilidad", color=SECUNDARIO, fontsize=11)
    ax.set_title(titulo_grafico, loc="left", fontsize=13, color=TINTA, pad=12)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=11)
    if len(series) > 1:
        ax.legend(loc="lower right", frameon=False, fontsize=11)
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
            border_color=BORDE,
        )
        if acomodar:
            self.pack(fill="x", padx=4, pady=9)
        self.modelo = modelo
        self.al_cambiar = al_cambiar
        self.nombres = {modelo.nodo(v).get("nombre", v): v for v in modelo.variables}
        self.etiquetas = {v: k for k, v in self.nombres.items()}
        texto_ui(self, "Consulta", 21, bold=True)
        self.consulta = tk.StringVar(value=self.etiquetas[consulta])
        self.selector = ctk.CTkOptionMenu(
            self,
            variable=self.consulta,
            values=list(self.nombres),
            command=self._cambiar,
            width=290,
            height=42,
            fg_color=SUAVE, button_color=SUAVE, button_hover_color="#DDE6D9",
            text_color=TINTA, dropdown_fg_color="white", dropdown_text_color=TINTA,
            dropdown_hover_color=SUAVE, font=fuente(16), dropdown_font=fuente(16),
            corner_radius=9,
        )
        self.selector.pack(anchor="w", fill="x", padx=20, pady=(2, 10))
        texto_ui(self, "Evidencias conocidas", 17, bold=True)
        self.estados, self.menus, self.filas = {}, {}, {}
        contenedor = ctk.CTkFrame(self, fg_color="transparent")
        contenedor.pack(fill="x", padx=20, pady=(0, 4))
        contenedor.columnconfigure(0, weight=1)
        evidencias = evidencias or {}
        for indice, variable in enumerate(modelo.variables):
            fila = ctk.CTkFrame(contenedor, fg_color="transparent")
            fila.grid(row=indice, column=0, sticky="ew", pady=3)
            fila.columnconfigure(0, weight=1)
            ctk.CTkLabel(
                fila,
                text=self.etiquetas[variable],
                anchor="w",
                justify="left",
                wraplength=245,
                width=190,
                text_color=TINTA,
                font=fuente(16),
            ).grid(row=0, column=0, sticky="w", padx=(0, 10))
            nombre_estado = next(
                n for n, s in ESTADOS.items() if s == evidencias.get(variable)
            )
            self.estados[variable] = tk.StringVar(value=nombre_estado)
            self.menus[variable] = ctk.CTkSegmentedButton(
                fila,
                values=list(ESTADOS),
                variable=self.estados[variable],
                command=self._cambiar,
                width=210,
                height=38,
                dynamic_resizing=False,
                selected_color=PRIMARIO,
                selected_hover_color="#3D5748",
                unselected_color=SUAVE,
                unselected_hover_color="#DDE6D9",
                text_color=TINTA,
                text_color_disabled=SECUNDARIO,
                font=fuente(15),
            )
            # CTkSegmentedButton comparte text_color entre los estados: el
            # seleccionado usa fondo salvia y texto oscuro para mantener contraste.
            self.menus[variable].configure(selected_color="#BBCDB0", selected_hover_color="#ACBF9F")
            self.menus[variable].grid(row=0, column=1, sticky="e")
            self.filas[variable] = fila
        self.formula = texto_ui(self, "", 14, color=SECUNDARIO)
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
    texto_ui(
        parent, notacion(resultado["consulta"], resultado["evidencias"]), 17, bold=True
    )
    texto_ui(parent, "Ambos algoritmos coinciden" if resultado["estado"] == "Coinciden"
             else "Verificación: " + resultado["estado"], 17,
             color=EXITO if resultado["estado"] == "Coinciden" else ERROR, bold=True)
    filas = []
    for estado in (0, 1):
        enum, dif = resultado["enumeracion"], resultado["diferencias"]
        filas.append(
            (
                "Ausente (0)" if estado == 0 else "Presente (1)",
                f"{enum[estado]:.10f}",
                f"{resultado['eliminacion'][estado]:.10f}",
                f"{dif[estado]:.2e}",
            )
        )
    tabla(
        parent,
        ["Estado", "Enumeración", "Eliminación · pgmpy", "Diferencia absoluta"],
        filas,
        2,
    )
    texto_ui(
        parent,
        "Coincidencia: diferencia ≤ 1e-8 en ambos estados, antes de redondear.",
        14,
        color=SECUNDARIO,
    )
