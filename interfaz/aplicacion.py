"""Una ventana con herramientas persistentes y navegación explícita."""

import customtkinter as ctk

from src.modelo import ModeloBayesiano
from src.sensibilidad import ExperimentoSensibilidad
from interfaz.analisis_sensibilidad import PantallaSensibilidad
from interfaz.comparacion import PantallaCasos
from interfaz.componentes import FONDO, PRIMARIO, TINTA, SECUNDARIO, SUAVE, fuente
from interfaz.diagnostico import PantallaDiagnostico


class Aplicacion(ctk.CTk):
    def __init__(self, modelo=None):
        ctk.set_appearance_mode("light")
        # Se conserva el tema original para no afectar los controles del grafo.
        ctk.set_default_color_theme("blue")
        super().__init__()
        self.modelo = modelo or ModeloBayesiano.cargar()
        self.experimento = ExperimentoSensibilidad(self.modelo)
        self.consulta, self.evidencias = "A", {}
        self.herramientas = {
            "Ejemplos de consulta": PantallaCasos,
            "Cambiar probabilidades": PantallaSensibilidad,
        }
        self.vistas = {}
        self.vista_actual = None
        self.title("LabDiagnóstico IA · LaboratorioDiagnostico")
        ancho = min(1440, self.winfo_screenwidth() - 60)
        alto = min(900, self.winfo_screenheight() - 70)
        self.geometry(f"{ancho}x{alto}")
        self.minsize(1100, 640)
        self.configure(fg_color=FONDO)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        cabecera = ctk.CTkFrame(self, fg_color="white", corner_radius=0)
        cabecera.grid(row=0, column=0, sticky="ew")
        cabecera.columnconfigure(1, weight=1)
        ctk.CTkLabel(
            cabecera, text="LD", width=44, height=44, corner_radius=12,
            fg_color=PRIMARIO, text_color="white", font=fuente(20, True),
        ).grid(row=0, column=0, rowspan=2, padx=(24, 12), pady=14)
        ctk.CTkLabel(
            cabecera, text="LabDiagnóstico IA", text_color=TINTA,
            anchor="w", font=fuente(28, True),
        ).grid(row=0, column=1, sticky="sw", pady=(10, 0))
        ctk.CTkLabel(
            cabecera, text="Motor eléctrico · diagnóstico probabilístico",
            anchor="w", text_color=SECUNDARIO, font=fuente(14),
        ).grid(row=1, column=1, sticky="nw", pady=(0, 10))
        self.menu_herramientas = ctk.CTkOptionMenu(
            cabecera, values=list(self.herramientas), command=self.abrir_herramienta,
            fg_color=SUAVE, button_color=SUAVE, button_hover_color="#DDE6D9",
            text_color=TINTA, dropdown_fg_color="white", dropdown_text_color=TINTA,
            dropdown_hover_color=SUAVE, font=fuente(16), dropdown_font=fuente(16),
            width=240, height=42, corner_radius=9,
        )
        self.menu_herramientas.set("Más opciones")
        self.menu_herramientas.grid(row=0, column=2, rowspan=2, padx=(12, 24))

        self.cuerpo = ctk.CTkScrollableFrame(
            self, fg_color=FONDO, corner_radius=0,
            scrollbar_button_color="#B4C1AD", scrollbar_button_hover_color="#899C80",
        )
        self.cuerpo.grid(row=1, column=0, sticky="nsew", padx=20, pady=(8, 4))
        self.pagina = PantallaDiagnostico(self.cuerpo, self)
        self.panel_herramienta = ctk.CTkFrame(self.cuerpo, fg_color="transparent")
        barra = ctk.CTkFrame(self.panel_herramienta, fg_color="transparent")
        barra.pack(fill="x", padx=4, pady=(0, 6))
        self.boton_volver = ctk.CTkButton(
            barra, text="← Volver al diagnóstico", width=225, height=40,
            fg_color=SUAVE, text_color=TINTA, hover_color="#DDE6D9",
            font=fuente(16), command=self.volver_diagnostico,
        )
        self.boton_volver.pack(side="left")
        self.contenido_herramienta = ctk.CTkFrame(self.panel_herramienta, fg_color="transparent")
        self.contenido_herramienta.pack(fill="both", expand=True)
        ctk.CTkLabel(
            self, text="EPN · Probabilidades simuladas. Modelo académico; no constituye un diagnóstico definitivo.",
            text_color=SECUNDARIO, font=fuente(14), anchor="w",
        ).grid(row=2, column=0, sticky="ew", padx=24, pady=(2, 10))
        self.bind("<Escape>", lambda _: self.volver_diagnostico())

    def _inicio(self):
        # CustomTkinter no expone una API pública para reposicionar el scroll.
        self.after_idle(lambda: self.cuerpo._parent_canvas.yview_moveto(0))

    def ver_resultado(self, widget):
        """Desplaza solo lo necesario para mostrar el resultado recién calculado."""
        def mostrar():
            if not widget.winfo_exists():
                return
            self.update_idletasks()
            canvas = self.cuerpo._parent_canvas
            alto_visible = canvas.winfo_height()
            alto_total = max(1, self.cuerpo.winfo_height())
            inicio = widget.winfo_rooty() - self.cuerpo.winfo_rooty()
            destino = inicio if widget.winfo_height() > alto_visible else max(
                0, inicio + widget.winfo_height() + 8 - alto_visible
            )
            canvas.yview_moveto(destino / alto_total)
        self.after_idle(mostrar)

    def volver_diagnostico(self):
        self.menu_herramientas.set("Más opciones")
        self.panel_herramienta.pack_forget()
        if self.pagina.editor.obtener() != (self.consulta, self.evidencias):
            self.pagina.editor.establecer(self.consulta, self.evidencias)
        self.pagina.pack(fill="both", expand=True)
        self._inicio()
        return self.pagina

    def navegar(self, nombre):
        if nombre == "Diagnosticar":
            return self.volver_diagnostico()
        return self.abrir_herramienta(nombre)

    def abrir_herramienta(self, nombre):
        if nombre not in self.herramientas:
            raise ValueError(f"Herramienta desconocida: {nombre}")
        self.menu_herramientas.set(nombre)
        self.pagina.pack_forget()
        if self.vista_actual is not None:
            self.vista_actual.pack_forget()
        self.panel_herramienta.pack(fill="both", expand=True)
        if nombre not in self.vistas:
            self.vistas[nombre] = self.herramientas[nombre](self.contenido_herramienta, self)
        self.vista_actual = self.vistas[nombre]
        self.vista_actual.pack(fill="both", expand=True)
        self._inicio()
        return self.vista_actual


def ejecutar():
    Aplicacion().mainloop()
