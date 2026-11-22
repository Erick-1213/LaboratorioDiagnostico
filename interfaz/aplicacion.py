"""Ventana única para diagnóstico y herramientas académicas."""

import customtkinter as ctk

from src.modelo import ModeloBayesiano
from src.sensibilidad import ExperimentoSensibilidad
from interfaz.analisis_sensibilidad import PantallaSensibilidad
from interfaz.comparacion import PantallaCasos
from interfaz.componentes import AZUL, FONDO, GRIS, OSCURO
from interfaz.diagnostico import PantallaDiagnostico


class Aplicacion(ctk.CTk):
    def __init__(self, modelo=None):
        ctk.set_appearance_mode("light")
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
        self.geometry("1260x850")
        self.minsize(1060, 720)
        self.configure(fg_color=FONDO)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        cabecera = ctk.CTkFrame(self, fg_color="white", corner_radius=0, height=80)
        cabecera.grid(row=0, column=0, sticky="ew")
        cabecera.columnconfigure(1, weight=1)
        ctk.CTkLabel(
            cabecera,
            text="LD",
            width=42,
            height=42,
            corner_radius=14,
            fg_color="#EDF2FA",
            text_color=AZUL,
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, rowspan=2, padx=(30, 12), pady=18)
        ctk.CTkLabel(
            cabecera,
            text="LaboratorioDiagnóstico",
            text_color=OSCURO,
            anchor="w",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=1, sticky="sw", pady=(17, 0))
        ctk.CTkLabel(
            cabecera,
            text="Motor eléctrico · diagnóstico probabilístico",
            anchor="w",
            text_color=GRIS,
            font=ctk.CTkFont(size=11),
        ).grid(row=1, column=1, sticky="nw", pady=(0, 17))
        self.menu_herramientas = ctk.CTkOptionMenu(
            cabecera,
            values=list(self.herramientas),
            command=self.abrir_herramienta,
            fg_color="#EFF3F8",
            button_color="#EFF3F8",
            button_hover_color="#E0E7F1",
            text_color=OSCURO,
            width=180,
            height=36,
            corner_radius=12,
        )
        self.menu_herramientas.set("Más opciones")
        self.menu_herramientas.grid(row=0, column=2, rowspan=2, padx=(10, 30))

        self.cuerpo = ctk.CTkScrollableFrame(self, fg_color=FONDO, corner_radius=0)
        self.cuerpo.grid(row=1, column=0, sticky="nsew", padx=20, pady=(16, 8))
        self.pagina = PantallaDiagnostico(self.cuerpo, self)
        self.panel_herramienta = ctk.CTkFrame(self.cuerpo, fg_color="transparent")
        barra = ctk.CTkFrame(self.panel_herramienta, fg_color="transparent")
        barra.pack(fill="x", padx=20, pady=(0, 12))
        ctk.CTkButton(
            barra,
            text="← Volver al diagnóstico",
            width=185,
            fg_color="transparent",
            text_color=AZUL,
            hover_color="#EAF0FA",
            command=self.volver_diagnostico,
        ).pack(side="left")
        self.contenido_herramienta = ctk.CTkFrame(
            self.panel_herramienta, fg_color="transparent"
        )
        self.contenido_herramienta.pack(fill="both", expand=True)

    def volver_diagnostico(self):
        self.menu_herramientas.set("Más opciones")
        self.panel_herramienta.pack_forget()
        if self.pagina.editor.obtener() != (self.consulta, self.evidencias):
            self.pagina.editor.establecer(self.consulta, self.evidencias)
        self.pagina.pack(fill="both", expand=True)
        return self.pagina

    def navegar(self, nombre):
        if nombre == "Diagnosticar":
            return self.volver_diagnostico()
        return self.abrir_herramienta(nombre)

    def abrir_herramienta(self, nombre):
        if nombre not in self.herramientas:
            raise ValueError(f"Herramienta desconocida: {nombre}")
        self.menu_herramientas.set("Más opciones")
        self.pagina.pack_forget()
        if self.vista_actual is not None:
            self.vista_actual.pack_forget()
        self.panel_herramienta.pack(fill="both", expand=True)
        if nombre not in self.vistas:
            self.vistas[nombre] = self.herramientas[nombre](
                self.contenido_herramienta, self
            )
        self.vista_actual = self.vistas[nombre]
        self.vista_actual.pack(fill="both", expand=True)
        return self.vista_actual


def ejecutar():
    Aplicacion().mainloop()
