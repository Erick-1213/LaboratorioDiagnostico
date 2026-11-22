"""Diagnóstico y grafo en una sola pantalla; herramientas bajo Más opciones."""

import customtkinter as ctk

from src.modelo import ModeloBayesiano
from src.sensibilidad import ExperimentoSensibilidad
from interfaz.analisis_sensibilidad import PantallaSensibilidad
from interfaz.comparacion import PantallaCasos, PantallaComparacion
from interfaz.componentes import AZUL, FONDO, GRIS, OSCURO
from interfaz.diagnostico import PantallaDiagnostico
from interfaz.tablas_probabilidad import PantallaTablas


class Aplicacion(ctk.CTk):
    def __init__(self, modelo=None):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        super().__init__()
        self.modelo = modelo or ModeloBayesiano.cargar()
        self.experimento = ExperimentoSensibilidad(self.modelo)
        self.consulta, self.evidencias = "A", {}
        self.ventanas = {}
        self.herramientas = {
            "Ejemplos de consulta": PantallaCasos,
            "Tablas de probabilidad": PantallaTablas,
            "Cambiar probabilidades": PantallaSensibilidad,
            "Comparar métodos": PantallaComparacion,
        }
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

    def navegar(self, nombre):
        """Los ejemplos vuelven a la consulta sin destruir el grafo."""
        if nombre == "Diagnosticar":
            self.pagina.editor.establecer(self.consulta, self.evidencias)
            self.deiconify()
            self.lift()
            return self.pagina
        return self.abrir_herramienta(nombre)

    def abrir_herramienta(self, nombre):
        self.menu_herramientas.set("Más opciones")
        if nombre not in self.herramientas:
            raise ValueError(f"Herramienta desconocida: {nombre}")
        existente = self.ventanas.get(nombre)
        if existente and existente.winfo_exists():
            existente.lift()
            existente.focus_set()
            return existente.vista
        ventana = ctk.CTkToplevel(self)
        ventana.title(nombre + " · LaboratorioDiagnostico")
        ventana.geometry("960x750")
        ventana.minsize(800, 620)
        ventana.configure(fg_color=FONDO)
        contenido = ctk.CTkScrollableFrame(ventana, fg_color=FONDO, corner_radius=0)
        contenido.pack(fill="both", expand=True, padx=20, pady=20)
        ventana.vista = self.herramientas[nombre](contenido, self)
        self.ventanas[nombre] = ventana
        return ventana.vista


def ejecutar():
    Aplicacion().mainloop()
