"""Edición experimental de parámetros con comparación del modelo original."""

import tkinter as tk
import customtkinter as ctk

from interfaz.componentes import (
    EditorConsulta, TINTA, SUAVE, SECUNDARIO, ERROR, EXITO,
    boton, fila_botones, fuente, grafico_barras, mostrar_comparacion,
    notacion, tabla, texto_ui as texto, titulo,
)


class PantallaSensibilidad(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        self.app = app
        self.experimento = app.experimento
        self.resultado = None
        titulo(self, "Cambiar probabilidades", "Experimento de sensibilidad · el modelo original se conserva.")
        self.columnas = ctk.CTkFrame(self, fg_color="transparent")
        self.columnas.pack(fill="x", pady=8)
        self.columnas.columnconfigure((0, 1), weight=1, uniform="sensibilidad")
        self.editor = EditorConsulta(
            self.columnas, app.modelo, "A", {"R": 1}, self.invalidar, acomodar=False,
        )
        self.editor.grid(row=0, column=0, sticky="new", padx=(0, 14))
        control = ctk.CTkFrame(self.columnas, fg_color="white", corner_radius=14)
        control.grid(row=0, column=1, sticky="new")
        texto(control, "Parámetro del modelo", 21, bold=True)
        self.variable = tk.StringVar(value="A")
        self.fila = tk.StringVar()
        self.valor = tk.StringVar()
        self.nombre_variable = tk.StringVar(value=self.editor.etiquetas["A"])
        self.selector_variable = self._menu(
            control, self.nombre_variable, list(self.editor.nombres), self.seleccionar_variable,
        )
        self.nombre_parametro = texto(control, "", 14, color=SECUNDARIO)
        self.menu_filas = self._menu(control, self.fila, ["Previa (sin padres)"], self.actualizar_valor)
        self.estado = texto(control, "", 14, color=SECUNDARIO)

        valores = ctk.CTkFrame(control, fg_color="transparent")
        valores.pack(fill="x", padx=20, pady=(2, 4))
        valores.columnconfigure(0, weight=1)
        ctk.CTkLabel(valores, text="Nuevo P(presente = 1)", font=fuente(16),
                     text_color=TINTA).grid(row=0, column=0, sticky="w")
        self.entrada_valor = ctk.CTkEntry(
            valores, textvariable=self.valor, width=130, height=42,
            border_color="#B4C1AD", fg_color="white", text_color=TINTA, font=fuente(17),
        )
        self.entrada_valor.grid(row=0, column=1, sticky="e")
        self.entrada_valor.bind("<Return>", lambda _: self.aplicar())
        self.complemento = texto(control, "", 14, color=SECUNDARIO)
        self.valor.trace_add("write", self.mostrar_complemento)
        acciones = fila_botones(control)
        self.boton_aplicar = boton(acciones, "Aplicar cambio", self.aplicar)
        self.boton_restaurar = boton(acciones, "Restaurar originales", self.restaurar, True)
        self.boton_ejemplo = boton(
            fila_botones(control), "Ejemplo: rodamiento 10 % → 20 %", self.obligatorio, True,
        )
        self.resumen_parametros = texto(control, "", 14, color=SECUNDARIO)
        self.actualizar_filas()

        self.boton_comparar = boton(fila_botones(self), "Comparar modelos", self.evaluar)
        self.salida = ctk.CTkFrame(self, fg_color="white", corner_radius=14)
        self.salida.pack(fill="x", pady=(4, 10))
        self.invalidar()

    @staticmethod
    def _menu(parent, variable, values, command):
        menu = ctk.CTkOptionMenu(
            parent, variable=variable, values=values, command=command,
            height=42, fg_color=SUAVE, button_color=SUAVE, button_hover_color="#DDE6D9",
            text_color=TINTA, dropdown_fg_color="white", dropdown_text_color=TINTA,
            dropdown_hover_color=SUAVE, font=fuente(16), dropdown_font=fuente(16),
        )
        menu.pack(fill="x", padx=20, pady=(2, 4))
        return menu

    def seleccionar_variable(self, nombre):
        self.variable.set(self.editor.nombres[nombre])
        self.actualizar_filas()

    def invalidar(self, *_):
        self.resultado = None
        if hasattr(self, "salida"):
            for widget in self.salida.winfo_children():
                widget.destroy()
            texto(self.salida, "Comparación de modelos sin ejecutar", 17, color=SECUNDARIO)

    def actualizar_filas(self, *_):
        variable = self.variable.get()
        self.nombre_variable.set(self.editor.etiquetas[variable])
        padres = self.app.modelo.padres(variable)
        self.nombre_parametro.configure(
            text="Condición de los padres: " + (", ".join(
                f"{p} · {self.app.modelo.nodo(p)['nombre']}" for p in padres
            ) if padres else "ninguno; probabilidad previa")
        )
        self.opciones = {}
        for fila in self.experimento.actual.filas(variable):
            clave = ", ".join(f"{p}={'Sí (1)' if v else 'No (0)'}"
                              for p, v in zip(padres, fila["padres"])) or "Previa (sin padres)"
            self.opciones[clave] = fila["padres"]
        self.menu_filas.configure(values=list(self.opciones))
        self.fila.set(next(iter(self.opciones)))
        self.actualizar_valor()

    def actualizar_valor(self, *_):
        variable = self.variable.get()
        padres = dict(zip(self.app.modelo.padres(variable), self.opciones[self.fila.get()]))
        p = self.experimento.actual.probabilidad(variable, 1, padres)
        original = self.app.modelo.probabilidad(variable, 1, padres)
        self.valor.set(f"{p:.8g}")
        self.estado.configure(
            text=f"P(1) original: {original:.6f}  ·  P(1) aplicado: {p:.6f}",
            text_color=SECUNDARIO,
        )
        cambios = []
        for v in self.app.modelo.variables:
            for fila in self.experimento.actual.filas(v):
                asignacion = dict(zip(self.app.modelo.padres(v), fila["padres"]))
                anterior = self.app.modelo.probabilidad(v, 1, asignacion)
                nuevo = fila["probabilidades"][1]
                if nuevo != anterior:
                    cambios.append(f"{v} {asignacion or '(previa)'}: {anterior:.2%} → {nuevo:.2%}")
        self.resumen_parametros.configure(text="Cambios aplicados: " + ("; ".join(cambios) or "ninguno"))

    def mostrar_complemento(self, *_):
        try:
            p = float(self.valor.get())
            if not 0 <= p <= 1:
                raise ValueError
            self.complemento.configure(
                text=f"Complemento automático: P(ausente = 0) = {1-p:.6f}", text_color=SECUNDARIO,
            )
        except ValueError:
            self.complemento.configure(
                text="Escribe un número entre 0 y 1 con punto decimal.", text_color=ERROR,
            )

    def aplicar(self):
        try:
            self.experimento.cambiar(
                self.variable.get(), self.opciones[self.fila.get()], float(self.valor.get()),
            )
            self.actualizar_valor()
            self.evaluar()
        except Exception as error:
            self.estado.configure(text=f"No se aplicó el cambio: {error}", text_color=ERROR)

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
        self.resultado = None
        try:
            q, e = self.editor.obtener()
            resultado = self.experimento.evaluar(q, e)
            self.resultado = resultado
            antes, despues = resultado["antes"], resultado["despues"]
            texto(self.salida, self.app.modelo.nodo(q)["nombre"] + " · " + notacion(q, e), 21, bold=True)
            texto(self.salida,
                  f"Presente: {antes['eliminacion'][1]:.4%} → {despues['eliminacion'][1]:.4%}",
                  30, bold=True)
            texto(self.salida, f"Cambio: {resultado['cambio_pp'][1]:+.4f} puntos porcentuales, "
                  "con las mismas evidencias.", 16, color=SECUNDARIO)
            tabla(self.salida, ["Estado", "Modelo original", "Modelo modificado", "Cambio (pp)"],
                  [("Ausente (0)" if s == 0 else "Presente (1)",
                    f"{antes['eliminacion'][s]:.6%}", f"{despues['eliminacion'][s]:.6%}",
                    f"{resultado['cambio_pp'][s]:+.6f}") for s in (0, 1)], 2)
            grafico_barras(self.salida, {
                "Original (pgmpy)": antes["eliminacion"],
                "Modificado (pgmpy)": despues["eliminacion"],
            }, "Distribución original y modificada")
            coinciden = antes["estado"] == despues["estado"] == "Coinciden"
            texto(self.salida, "✓ Algoritmos verificados en ambos modelos" if coinciden
                  else f"Verificación · Original: {antes['estado']} · Modificado: {despues['estado']}",
                  16, color=EXITO if coinciden else ERROR, bold=True)
            detalle = ctk.CTkFrame(self.salida, fg_color="transparent")
            boton(fila_botones(self.salida), "Ver comparación numérica",
                  lambda: self.alternar_detalle(detalle, antes, despues), True)
        except Exception as error:
            texto(self.salida, f"No se pudo evaluar la consulta. Revisa los parámetros. {error}", color=ERROR)
        self.app.ver_resultado(self.salida)

    @staticmethod
    def alternar_detalle(detalle, antes, despues):
        if detalle.winfo_manager():
            detalle.pack_forget()
        else:
            if not detalle.winfo_children():
                texto(detalle, "Modelo original", 20, bold=True)
                mostrar_comparacion(detalle, antes)
                texto(detalle, "Modelo modificado", 20, bold=True)
                mostrar_comparacion(detalle, despues)
            detalle.pack(fill="x", pady=(0, 12))
