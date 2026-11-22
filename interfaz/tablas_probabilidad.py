import customtkinter as ctk

from interfaz.componentes import GRIS, VERDE, tabla, tarjeta, texto, titulo


def mostrar_tabla_nodo(parent, modelo, variable):
    nodo = modelo.nodo(variable)
    texto(parent, f"{variable} · {nodo['nombre']}", 18, bold=True)
    texto(
        parent,
        f"Estados: 0 = ausente; 1 = presente. Padres: {', '.join(modelo.padres(variable)) or 'ninguno (previa)'}.",
        color=GRIS,
    )
    filas = []
    for fila in modelo.filas(variable):
        condicion = (
            ", ".join(
                f"{p}={s}" for p, s in zip(modelo.padres(variable), fila["padres"])
            )
            or "Previa"
        )
        p0, p1 = fila["probabilidades"]
        filas.append((condicion, f"{p0:.6f}", f"{p1:.6f}", f"{p0 + p1:.6f}"))
    tabla(parent, ["Condición", "P(0)", "P(1)", "Suma"], filas, len(filas))
    texto(parent, nodo["justificacion"])
    texto(parent, "✓ Distribuciones completas y normalizadas.", color=VERDE)


class PantallaTablas(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        titulo(
            self,
            "Los números que usa el modelo",
            "Cada fila indica la probabilidad de que una falla o síntoma esté presente o ausente. Los valores son simulados.",
        )
        for variable in app.modelo.variables:
            mostrar_tabla_nodo(tarjeta(self), app.modelo, variable)
