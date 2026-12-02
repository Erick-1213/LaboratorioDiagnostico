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

No necesitas copiar .venv, cachés, resultados, tests ni documentos para ejecutar el programa en otro equipo. Debes instalar Python y las dependencias allí.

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

La interfaz necesita un escritorio gráfico. Si Tk no abre, comprobar la instalación mediante `python -m tkinter`.

## Interfaz

El diagnóstico y el grafo permanecen en una sola ventana.

- Elige la variable que quieres consultar y marca las demás como Sí, No o No sé.
- Pulsa **Calcular diagnóstico** para obtener los estados presente y ausente en la sección de resultados, debajo de la consulta y el grafo. En ventanas pequeñas se desplaza lo necesario para mostrar el resultado.
- Las tablas de probabilidad se ven junto a los óvalos del grafo. Muestran P(1); el complemento es P(0) = 1 − P(1).
- Los nodos no abren ventanas ni tablas duplicadas.
- **Ampliar** ocupa la misma pantalla con el grafo. **Reducir** vuelve a mostrar las observaciones a su lado, conservando la consulta.
- **Ver inferencia y comparación** despliega ambos algoritmos, diferencias y barras debajo del resultado.
- **Más opciones** contiene **Ejemplos de consulta** y **Cambiar probabilidades**. Las tablas se consultan en el grafo y la comparación de métodos en **Ver inferencia y comparación**, sin vistas duplicadas. **Volver al diagnóstico** o la tecla **Esc** regresa a la consulta.

Los experimentos actualizan el complemento automáticamente, persisten durante la sesión y pueden restaurarse sin escribir el JSON base.

Las carpetas src e interfaz utilizan paquetes de espacio de nombres de Python 3; no necesitan archivos __init__.py vacíos. Las funciones __init__ de las clases sí inicializan los objetos y se conservan. Los archivos .pyc son cachés generados por Python y no forman parte del código fuente.

## Código simplificado

main.py solo inicia la aplicación. Las consultas, los ejemplos y la sensibilidad se usan desde la interfaz. Se retiraron las opciones de consola y el empaquetado ZIP.

Las validaciones conservadas comprueban probabilidades entre 0 y 1, distribuciones normalizadas, combinaciones de padres, máximo dos padres, ausencia de ciclos y evidencias válidas. La enumeración usa bucles explícitos para multiplicar, sumar y normalizar; la comparación ejecuta directamente ambos métodos.

Se conservan los colores verde y salvia, tipografía, disposición y herramientas de esta copia. La implementación es asistida por IA y debe comprenderse y revisarse con el equipo.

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
