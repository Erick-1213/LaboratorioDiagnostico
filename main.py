"""Inicio gráfico, consultas reproducibles y distribución mínima."""

import argparse
import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from src.modelo import RAIZ, ModeloBayesiano, cargar_casos


def crear_paquete(destino):
    """Incluye solo el programa: sin entorno, pruebas, cachés ni informes."""
    archivos = [RAIZ / "main.py", RAIZ / "requirements.txt", RAIZ / "README.md"]
    for carpeta, patron in (("src", "*.py"), ("interfaz", "*.py"), ("datos", "*.json")):
        archivos.extend(sorted((RAIZ / carpeta).glob(patron)))
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destino, "w", compression=ZIP_DEFLATED) as paquete:
        for archivo in archivos:
            if archivo.name == "README.md":
                # Las guías académicas no forman parte del paquete de ejecución.
                instrucciones = archivo.read_text(encoding="utf-8").split(
                    "\n## Material de apoyo"
                )[0]
                paquete.writestr("README.md", instrucciones.encode("utf-8"))
            else:
                paquete.write(archivo, archivo.relative_to(RAIZ))
    return {
        "paquete": str(destino),
        "archivos": [str(p.relative_to(RAIZ)) for p in archivos],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="LabDiagnóstico IA · probabilidades simuladas"
    )
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument(
        "--casos", action="store_true", help="Ejecutar los cuatro casos académicos"
    )
    grupo.add_argument("--consulta", help="Variable de consulta: A, B, V, R o T")
    grupo.add_argument(
        "--sensibilidad", action="store_true", help="Experimento A: 0.10 a 0.20"
    )
    grupo.add_argument(
        "--empaquetar",
        action="store_true",
        help="Crear ZIP con solo los archivos de ejecución",
    )
    parser.add_argument("--evidencia", nargs="*", default=[], metavar="R=1")
    parser.add_argument(
        "--salida", type=Path, help="Archivo JSON de resultados o ZIP del programa"
    )
    args = parser.parse_args(argv)
    if args.evidencia and not args.consulta:
        parser.error("--evidencia requiere --consulta")
    try:
        if args.empaquetar:
            resultado = crear_paquete(
                args.salida or RAIZ / "resultados" / "LabDiagnostico.zip"
            )
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
            return 0
        modelo = ModeloBayesiano.cargar()
        if args.casos:
            from src.comparacion import comparar

            resultado = []
            for caso in cargar_casos():
                r = comparar(modelo, caso["consulta"], caso["evidencias"])
                r["id"] = caso["id"]
                r["error_referencia"] = max(
                    abs(r["eliminacion"][s] - caso["esperado"][str(s)]) for s in (0, 1)
                )
                resultado.append(r)
        elif args.consulta:
            from src.comparacion import comparar

            evidencias = {}
            for cadena in args.evidencia:
                v, estado = cadena.split("=")
                if v in evidencias:
                    raise ValueError(f"Evidencia duplicada: {v}.")
                evidencias[v] = int(estado)
            resultado = comparar(modelo, args.consulta, evidencias)
        elif args.sensibilidad:
            from src.sensibilidad import ExperimentoSensibilidad

            experimento = ExperimentoSensibilidad(modelo)
            experimento.cambiar("A", [], 0.20)
            resultado = experimento.evaluar("A", {"R": 1})
        else:
            if args.salida:
                parser.error(
                    "--salida requiere --casos, --consulta, --sensibilidad o --empaquetar"
                )
            from interfaz.aplicacion import ejecutar

            ejecutar()
            return 0
        salida = json.dumps(resultado, ensure_ascii=False, indent=2, allow_nan=False)
        print(salida)
        if args.salida:
            args.salida.parent.mkdir(parents=True, exist_ok=True)
            args.salida.write_text(salida + "\n", encoding="utf-8")
        return 0
    except Exception as error:
        print(f"No se pudo completar la operación: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
