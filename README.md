# LabDiagnóstico IA

Sistema académico de diagnóstico de un motor eléctrico mediante redes bayesianas, para Inteligencia Artificial de la Escuela Politécnica Nacional.

Integrantes: Dayana, Erick, Josué, Erick Toapanta y José.

**Ambos métodos están implementados y conectados:** enumeración independiente de pgmpy y eliminación de variables con pgmpy. Las probabilidades son simuladas; no son diagnósticos definitivos ni parámetros validados experimentalmente.

## Archivos necesarios para ejecutar

```text
LaboratorioDiagnostico/
├── main.py
├── requirements.txt
├── datos/
│   ├── red_bayesiana.json
│   └── casos_prueba.json
├── src/             # Conservar completos sus archivos .py
└── interfaz/        # Conservar completos sus archivos .py
```

No necesitas copiar .venv, cachés, resultados, tests ni documentos para ejecutar el programa en otro equipo. Debes instalar Python y las dependencias allí. El ZIP mínimo generado en resultados/LabDiagnostico.zip contiene el programa y estas instrucciones; no contiene esas carpetas de apoyo.

## Instalar y abrir

Python 3.12–3.14, excepto 3.14.1 (restricción de NetworkX 3.7). Versiones directas fijadas en requirements.txt. Instalar requiere Internet; la aplicación funciona localmente sin servicios externos, sensores ni entrenamiento.

Windows, desde la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Si el entorno ya existe, bastan los dos últimos comandos. No es necesario activarlo ni modificar políticas de PowerShell.

Linux, con Tk disponible (por ejemplo, paquetes python3-tk y python3-venv en Debian/Ubuntu para la versión seleccionada):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

La interfaz necesita un escritorio gráfico. Las consultas de consola no requieren pantalla. Si Tk no abre, comprobar la instalación mediante `python -m tkinter`.

## Diagnóstico en una sola pantalla

La aplicación abre directamente con las observaciones y el resultado a la izquierda, y el grafo a la derecha. No hay barra lateral ni secciones separadas de «Entender el modelo» o «Comprobar resultados».

- **Quiero consultar:** selecciona la falla o el síntoma que deseas estimar.
- **Lo que observo:** marca Sí, No o No sé para las otras variables.
- **Calcular probabilidad:** muestra las probabilidades de presente y ausente debajo de las observaciones.
- **Grafo:** muestra los nodos padres A y B arriba, y los síntomas V, R y T debajo. Refleja inmediatamente los cambios de la consulta y las observaciones.
- **Seleccionar un nodo:** abre su significado y tabla de probabilidades.
- **Ver cálculo y comparación:** despliega ambos métodos, diferencias, barras y variables no observadas.

El menú discreto **Más opciones** conserva los ejemplos de consulta, las tablas, el cambio de probabilidades y la comparación independiente de métodos. Son herramientas secundarias; no hace falta abrirlas para diagnosticar.

Los ejemplos pueden enviarse a la consulta principal. Las modificaciones experimentales conservan su complemento, persisten durante la sesión y se pueden restaurar; no sobrescriben el JSON original.

## Consultas desde consola

```powershell
.\.venv\Scripts\python.exe main.py --consulta A --evidencia R=1 V=0
.\.venv\Scripts\python.exe main.py --consulta R
.\.venv\Scripts\python.exe main.py --casos --salida resultados/casos.json
.\.venv\Scripts\python.exe main.py --sensibilidad --salida resultados/sensibilidad.json
.\.venv\Scripts\python.exe main.py --empaquetar
```

En Linux sustituye el ejecutable por `.venv/bin/python`. Para repartir el programa, extrae el ZIP en otra carpeta e instala allí requirements.txt. La distribución mínima funciona sin el proyecto original.

## Modelo y resultados

Variables binarias: A = falla de rodamiento; B = falla de ventilación; V = vibración excesiva; R = ruido anormal; T = sobrecalentamiento. Estado 0 = ausente, 1 = presente. El desconocimiento no es un tercer estado.

Aristas: A→V, A→R, B→R, B→T. R es compartido y tiene dos padres. Ambas averías pueden ocurrir simultáneamente.

`P(A,B,V,R,T)=P(A)P(B)P(V|A)P(R|A,B)P(T|B)`.

A y B son independientes a priori. Observar el síntoma compartido R puede inducir dependencia entre ellas. Dadas las causas, los síntomas se suponen independientes. No se modelan tiempo, severidad, carga ni otras causas de forma explícita.

| Consulta | P(0) | P(1) |
|---|---:|---:|
| P(A \| R=1) | 61.764706 % | 38.235294 % |
| P(B \| R=1,T=1) | 8.602151 % | 91.397849 % |
| P(A \| R=1,V=0) | 87.906977 % | 12.093023 % |
| P(T \| B=1) | 15 % | 85 % |

Son resultados calculados, no valores fijos devueltos por los algoritmos. Con la previa A=0.20, P(A=1|R=1) pasa a 58.208955 %, un aumento de 19.973661 puntos porcentuales.
