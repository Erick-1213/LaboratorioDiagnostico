import customtkinter as ctk

from src.comparacion import comparar
from src.modelo import cargar_casos
from interfaz.componentes import (
    EditorConsulta,
    GRIS,
    ROJO,
    boton,
    fila_botones,
    mostrar_comparacion,
    notacion,
    tarjeta,
    texto,
    titulo,
)


class PantallaComparacion(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        self.app = app
        titulo(
            self,
            "¿Obtienen lo mismo los dos métodos?",
            "La enumeración recorre posibilidades. La eliminación combina factores. Ambos deben calcular la misma distribución.",
        )
        self.editor = EditorConsulta(
            self, app.modelo, app.consulta, app.evidencias, self.actualizar
        )
        boton(fila_botones(self), "Ejecutar comparación", self.calcular)
        self.salida = tarjeta(self)
        texto(
            self.salida,
            "Selecciona una consulta y ejecuta ambos métodos para comprobar sus resultados.",
            color=GRIS,
        )

    def actualizar(self, consulta, evidencias):
        self.app.consulta, self.app.evidencias = consulta, evidencias
        if hasattr(self, "salida"):
            for w in self.salida.winfo_children():
                w.destroy()
            texto(
                self.salida, "Consulta modificada. Ejecuta la comparación.", color=GRIS
            )

    def calcular(self):
        for widget in self.salida.winfo_children():
            widget.destroy()
        try:
            q, e = self.editor.obtener()
            mostrar_comparacion(self.salida, comparar(self.app.modelo, q, e))
        except Exception as error:
            texto(self.salida, str(error), color=ROJO)


class PantallaCasos(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        self.app = app
        titulo(
            self,
            "Cuatro ejemplos para comprobar el proyecto",
            "Son consultas preparadas para revisar ruido, calentamiento, ausencia de vibración y predicción de síntomas.",
        )
        boton(fila_botones(self), "Ejecutar todos los casos", self.ejecutar)
        self.salida = ctk.CTkFrame(self, fg_color="transparent")
        self.salida.pack(fill="x")
        self.presentar(False)

    def presentar(self, ejecutar):
        for widget in self.salida.winfo_children():
            widget.destroy()
        for caso in cargar_casos():
            card = tarjeta(self.salida)
            q, e = caso["consulta"], caso["evidencias"]
            texto(
                card,
                f"Caso {caso['id']} · {self.app.modelo.nodo(q)['nombre']}",
                18,
                bold=True,
            )
            texto(card, caso["descripcion"])
            ocultas = [v for v in self.app.modelo.variables if v != q and v not in e]
            texto(
                card,
                f"{notacion(q, e)} · Variables no observadas: {', '.join(ocultas)}.",
                12,
                color=GRIS,
            )
            boton(
                fila_botones(card),
                "Abrir esta consulta",
                lambda consulta=q, evidencias=e: self.abrir(consulta, evidencias),
                True,
            )
            if ejecutar:
                try:
                    resultado = comparar(self.app.modelo, q, e)
                    mostrar_comparacion(card, resultado)
                    error_ref = max(
                        abs(resultado["eliminacion"][s] - caso["esperado"][str(s)])
                        for s in (0, 1)
                    )
                    texto(
                        card,
                        f"Referencia matemática: {'correcta' if error_ref <= 1e-8 else 'difiere'}. "
                        f"Diferencia máxima: {error_ref:.2e}. La verificación entre algoritmos sigue el estado indicado arriba.",
                    )
                    texto(card, caso["interpretacion"])
                except Exception as error:
                    texto(card, str(error), color=ROJO)
            else:
                texto(card, "Resultados aún no ejecutados.", color=GRIS)

    def ejecutar(self):
        self.presentar(True)

    def abrir(self, consulta, evidencias):
        self.app.consulta, self.app.evidencias = consulta, dict(evidencias)
        self.app.navegar("Diagnosticar")
        self.app.pagina.calcular()
        ventana = self.winfo_toplevel()
        if ventana is not self.app:
            ventana.destroy()
