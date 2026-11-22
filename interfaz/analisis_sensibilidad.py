import tkinter as tk

import customtkinter as ctk

from interfaz.componentes import (
    EditorConsulta,
    GRIS,
    ROJO,
    boton,
    fila_botones,
    grafico_barras,
    mostrar_comparacion,
    tabla,
    tarjeta,
    texto,
    titulo,
)


class PantallaSensibilidad(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        self.app = app
        self.experimento = app.experimento
        titulo(
            self,
            "¿Qué pasa si cambian las probabilidades?",
            "Compara la misma consulta antes y después de cambiar un parámetro. El modelo original se conserva.",
        )
        self.editor = EditorConsulta(self, app.modelo, "A", {"R": 1}, self.invalidar)
        control = tarjeta(self)
        texto(control, "Elige qué probabilidad quieres cambiar", 17, bold=True)
        texto(
            control,
            "Selecciona la variable, la condición de sus padres y la nueva probabilidad del estado presente (1).",
            12,
            color=GRIS,
        )
        self.nombre_parametro = texto(control, "", 14, bold=True)
        self.variable = tk.StringVar(value="A")
        self.fila = tk.StringVar()
        self.valor = tk.StringVar(value="0.20")
        fila = fila_botones(control)
        ctk.CTkOptionMenu(
            fila,
            values=list(app.modelo.variables),
            variable=self.variable,
            command=self.actualizar_filas,
            width=90,
        ).pack(side="left", padx=5)
        self.menu_filas = ctk.CTkOptionMenu(
            fila, variable=self.fila, command=self.actualizar_valor, width=220
        )
        self.menu_filas.pack(side="left", padx=5)
        ctk.CTkLabel(fila, text="P(1) =").pack(side="left", padx=5)
        ctk.CTkEntry(fila, textvariable=self.valor, width=90).pack(side="left", padx=5)
        self.complemento = texto(control, "", 12, color=GRIS)
        self.valor.trace_add("write", self.mostrar_complemento)
        acciones = fila_botones(control)
        boton(acciones, "Aplicar parámetro", self.aplicar)
        boton(acciones, "Restaurar originales", self.restaurar, True)
        boton(
            fila_botones(control),
            "Ejemplo del proyecto: rodamiento 10 % → 20 %",
            self.obligatorio,
            True,
        )
        self.estado = texto(control, "", color=GRIS)
        self.resumen_parametros = texto(control, "", 12, color=GRIS)
        self.actualizar_filas()
        self.salida = tarjeta(self)
        boton(fila_botones(self), "Comparar modelos", self.evaluar)
        texto(
            self.salida,
            "Aplica un cambio o ejecuta el experimento obligatorio.",
            color=GRIS,
        )

    def invalidar(self, *_):
        if hasattr(self, "salida"):
            for w in self.salida.winfo_children():
                w.destroy()
            texto(
                self.salida,
                "Consulta o parámetros modificados. Compara los modelos para actualizar.",
                color=GRIS,
            )

    def actualizar_filas(self, *_):
        variable = self.variable.get()
        self.nombre_parametro.configure(text=self.app.modelo.nodo(variable)["nombre"])
        self.opciones = {}
        for fila in self.experimento.actual.filas(variable):
            clave = (
                ", ".join(
                    f"{p}={v}"
                    for p, v in zip(self.app.modelo.padres(variable), fila["padres"])
                )
                or "Previa (sin padres)"
            )
            self.opciones[clave] = fila["padres"]
        self.menu_filas.configure(values=list(self.opciones))
        self.fila.set(next(iter(self.opciones)))
        self.actualizar_valor()

    def actualizar_valor(self, *_):
        variable = self.variable.get()
        padres = dict(
            zip(self.app.modelo.padres(variable), self.opciones[self.fila.get()])
        )
        p = self.experimento.actual.probabilidad(variable, 1, padres)
        original = self.app.modelo.probabilidad(variable, 1, padres)
        self.valor.set(f"{p:.8g}")
        self.estado.configure(
            text=f"{variable}, {self.fila.get()}: original P(1)={original:.6f}; experimental P(1)={p:.6f}, P(0)={1-p:.6f}.",
            text_color=GRIS,
        )
        cambios = []
        for v in self.app.modelo.variables:
            for fila in self.experimento.actual.filas(v):
                asignacion = dict(zip(self.app.modelo.padres(v), fila["padres"]))
                anterior = self.app.modelo.probabilidad(v, 1, asignacion)
                nuevo = fila["probabilidades"][1]
                if nuevo != anterior:
                    cambios.append(
                        f"{v} {asignacion or '(previa)'}: {anterior:.2%} → {nuevo:.2%}"
                    )
        self.resumen_parametros.configure(
            text="Cambios aplicados: " + ("; ".join(cambios) or "ninguno")
        )

    def mostrar_complemento(self, *_):
        try:
            p = float(self.valor.get())
            if not 0 <= p <= 1:
                raise ValueError
            self.complemento.configure(
                text=f"Complemento automático: P(0) = {1-p:.6f}", text_color=GRIS
            )
        except ValueError:
            self.complemento.configure(
                text="Introduce un número entre 0 y 1, usando punto decimal.",
                text_color=ROJO,
            )

    def aplicar(self):
        try:
            self.experimento.cambiar(
                self.variable.get(),
                self.opciones[self.fila.get()],
                float(self.valor.get()),
            )
            self.actualizar_valor()
            self.invalidar()
            self.evaluar()
        except Exception as error:
            self.estado.configure(
                text=f"No se aplicó el cambio: {error}", text_color=ROJO
            )

    def restaurar(self):
        self.experimento.restaurar()
        self.actualizar_filas()
        self.evaluar()

    def obligatorio(self):
        self.experimento.restaurar()
        self.variable.set("A")
        self.actualizar_filas()
        self.valor.set("0.20")
        self.editor.establecer("A", {"R": 1})
        self.aplicar()

    def evaluar(self):
        for widget in self.salida.winfo_children():
            widget.destroy()
        try:
            q, e = self.editor.obtener()
            resultado = self.experimento.evaluar(q, e)
            antes, despues = resultado["antes"], resultado["despues"]
            tabla(
                self.salida,
                ["Estado", "Original", "Modificado", "Cambio (pp)"],
                [
                    (
                        s,
                        f"{antes['eliminacion'][s]:.6%}",
                        f"{despues['eliminacion'][s]:.6%}",
                        f"{resultado['cambio_pp'][s]:+.6f}",
                    )
                    for s in (0, 1)
                ],
                2,
            )
            grafico_barras(
                self.salida,
                {
                    "Original (pgmpy)": antes["eliminacion"],
                    "Modificado (pgmpy)": despues["eliminacion"],
                },
                "Efecto del cambio de parámetros",
            )
            texto(
                self.salida,
                f"El cambio del estado presente es {resultado['cambio_pp'][1]:+.4f} puntos porcentuales "
                "manteniendo la misma evidencia. Las probabilidades previas y las verosimilitudes determinan conjuntamente la posterior.",
            )
            texto(self.salida, "Modelo original", 17, bold=True)
            mostrar_comparacion(self.salida, antes)
            texto(self.salida, "Modelo experimental", 17, bold=True)
            mostrar_comparacion(self.salida, despues)
        except Exception as error:
            texto(self.salida, f"No se pudo evaluar: {error}", color=ROJO)
