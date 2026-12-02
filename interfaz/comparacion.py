"""Cuatro casos académicos con resultados de ambos métodos."""

import customtkinter as ctk

from src.comparacion import comparar
from src.modelo import cargar_casos
from interfaz.componentes import (
    SECUNDARIO, ERROR, EXITO,
    boton, fila_botones, mostrar_comparacion, notacion, tarjeta,
    texto_ui as texto, titulo,
)


class PantallaCasos(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        self.app = app
        self.resultados = {}
        titulo(self, "Ejemplos de consulta")
        boton(fila_botones(self), "Ejecutar los cuatro casos", self.ejecutar)
        self.salida = ctk.CTkFrame(self, fg_color="transparent")
        self.salida.pack(fill="x")
        self.presentar(False)

    def presentar(self, ejecutar):
        for widget in self.salida.winfo_children():
            widget.destroy()
        self.resultados = {}
        for caso in cargar_casos():
            card = tarjeta(self.salida)
            q, e = caso["consulta"], caso["evidencias"]
            texto(card, f"Caso {caso['id']} · {self.app.modelo.nodo(q)['nombre']}", 21, bold=True)
            texto(card, caso["descripcion"], 16)
            evidencia = "; ".join(
                f"{self.app.modelo.nodo(v)['nombre']}: {'Sí' if s else 'No'}"
                for v, s in e.items()
            ) or "ninguna"
            texto(card, notacion(q, e) + " · Evidencias: " + evidencia, 14, color=SECUNDARIO)
            ocultas = [self.app.modelo.nodo(v)["nombre"] for v in self.app.modelo.variables
                       if v != q and v not in e]
            texto(card, "No observadas: " + (", ".join(ocultas) or "ninguna"), 14, color=SECUNDARIO)
            acciones = fila_botones(card)
            boton(acciones, "Abrir consulta", lambda consulta=q, evidencias=e: self.abrir(consulta, evidencias), True)
            if not ejecutar:
                continue
            try:
                resultado = comparar(self.app.modelo, q, e)
                self.resultados[caso["id"]] = resultado
                p = resultado["eliminacion"]
                texto(card, f"Presente: {p[1]:.4%}     ·     Ausente: {p[0]:.4%}", 24, bold=True)
                coincide = resultado["estado"] == "Coinciden"
                texto(card, "✓ Ambos algoritmos coinciden" if coincide else
                      "Comparación: " + resultado["estado"], 16,
                      color=EXITO if coincide else ERROR, bold=True)
                error_ref = max(abs(p[s] - caso["esperado"][str(s)]) for s in (0, 1))
                texto(card, f"Referencia: {'correcta' if error_ref <= 1e-8 else 'difiere'} · "
                      f"Diferencia máxima: {error_ref:.2e}", 14,
                      color=SECUNDARIO if error_ref <= 1e-8 else ERROR)
                texto(card, caso["interpretacion"], 16)
                detalle = ctk.CTkFrame(card, fg_color="transparent")
                boton(acciones, "Comparación numérica",
                      lambda marco=detalle, r=resultado: self.alternar(marco, r), True)
            except Exception as error:
                texto(card, f"No se pudo ejecutar este caso: {error}", color=ERROR)

    @staticmethod
    def alternar(marco, resultado):
        if marco.winfo_manager():
            marco.pack_forget()
        else:
            if not marco.winfo_children():
                mostrar_comparacion(marco, resultado)
            marco.pack(fill="x", pady=(0, 10))

    def ejecutar(self):
        self.presentar(True)

    def abrir(self, consulta, evidencias):
        self.app.consulta, self.app.evidencias = consulta, dict(evidencias)
        self.app.navegar("Diagnosticar")
        self.app.pagina.calcular()
