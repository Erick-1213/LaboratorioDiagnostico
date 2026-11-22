"""Integración explícita: una enumeración pendiente nunca se declara verificada."""

import math

from src.enumeracion import inferir_enumeracion
from src.validaciones import validar_consulta
from src.verificacion import inferir_eliminacion

TOLERANCIA = 1e-8


def comparar(modelo, consulta, evidencias=None):
    evidencias = validar_consulta(modelo, consulta, evidencias)
    eliminacion = inferir_eliminacion(modelo, consulta, evidencias)
    resultado = {
        "consulta": consulta,
        "evidencias": evidencias,
        "ocultas": [
            v for v in modelo.variables if v != consulta and v not in evidencias
        ],
        "eliminacion": eliminacion,
        "enumeracion": None,
        "diferencias": None,
        "estado": "Pendiente",
        "detalle": "",
    }
    try:
        enumeracion = inferir_enumeracion(modelo, consulta, evidencias)
    except NotImplementedError as error:
        resultado["detalle"] = str(error)
        return resultado
    except Exception as error:
        resultado.update(estado="Error", detalle=f"Error en enumeración: {error}")
        return resultado
    if (
        not isinstance(enumeracion, dict)
        or set(enumeracion) != {0, 1}
        or any(
            type(p) not in (float, int) or not math.isfinite(p) or not 0 <= p <= 1
            for p in enumeracion.values()
        )
        or not math.isclose(
            sum(enumeracion.values()), 1.0, rel_tol=0, abs_tol=TOLERANCIA
        )
    ):
        resultado.update(
            estado="Error",
            detalle="Enumeración no devuelve una distribución binaria válida.",
        )
        return resultado
    diferencias = {s: abs(enumeracion[s] - eliminacion[s]) for s in (0, 1)}
    resultado.update(
        enumeracion=enumeracion,
        diferencias=diferencias,
        estado="Coinciden" if max(diferencias.values()) <= TOLERANCIA else "Difieren",
    )
    return resultado
