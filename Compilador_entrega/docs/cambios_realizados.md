# Cambios realizados para completar el compilador

## Base respetada

Se conservaron los nombres y responsabilidades que aparecen en las plantillas: `Token`, `LexicalError`, `Lexer`, `ASTNode`, `ParseError`, `Parser`, `Symbol`, `SemanticError`, `SymbolTable`, `SemanticAnalyzer`, `Quad`, `IntermediateCodeGenerator` y `MipsGenerator`. La implementación es Python puro y usa módulos estándar.

## Fase 1 — `lexer.py`

- Se completó la especificación de tokens para tipos, palabras reservadas, identificadores, enteros, flotantes, cadenas, operadores y delimitadores.
- Se añadieron comentarios `//` y `/* ... */`.
- Se añadieron errores de cadenas/comentarios sin cerrar y caracteres inválidos.
- Se mantienen línea y columna, y el escaneo continúa después de caracteres inválidos.
- Las cadenas con comilla simple se normalizan a representación entre comillas dobles para el ensamblador.

## Fase 2 — `sintactico.py`

- Se implementó un parser descendente recursivo, con un método por construcción.
- Se implementaron declaraciones, funciones, parámetros, bloques, asignaciones, llamadas, `if/else`, `while`, `for`, `return`, `break`, `continue` y sentencias vacías.
- Se implementaron niveles de precedencia de expresiones.
- Se implementó recuperación en modo pánico y acumulación de errores en una corrida.
- Se conservó el AST con ubicación de línea/columna.

## Fase 3 — `semantico.py`

- Se completaron `SymbolTable.declare` y `lookup`.
- Se implementó el registro previo de firmas de funciones para soportar recursión.
- Se implementaron ámbitos anidados, sombreado y cierre de ámbitos.
- Se implementaron tipos en cada expresión (`node.type`).
- Se implementaron las seis verificaciones derivadas del verificador recibido: sombreado, variable fuera de ámbito, redeclaración, asignación `float` a `int`, supresión de errores en cascada y múltiples errores en una ejecución.
- Se añadieron comprobaciones de funciones, argumentos, condiciones, retornos y uso de `break`/`continue`.

## Fase 4A — `intermedio.py`

- Se completó la traducción de declaraciones y valores por defecto.
- Se implementaron funciones, ámbitos, `if`, `while`, `for`, `return`, llamadas, expresiones binarias/unarias y conversiones `int` a `float`.
- Se implementó el renombrado de variables ocultas para preservar el sombreado en el código lineal.
- Se mantuvo el formato de cuádruplos de la plantilla.

## Fase 4B — `mips.py`

- Se completaron operaciones aritméticas, comparaciones, menos unario, negación lógica e `if_false`.
- Se implementó la detección de división entre cero.
- Se implementó la convención de llamadas y registros de activación para funciones recursivas.
- Se implementó el límite de 1000 llamadas anidadas.
- Se implementó el error de función no void que termina sin `return`.
- Se añadió soporte para imprimir enteros, doubles y cadenas; aritmética double y comparación de cadenas.
- Se corrigió el direccionamiento de variables globales para que utilicen etiquetas en `.data`, no slots locales.

## Integración y pruebas

- Se creó `main.py` con `--tokens`, `--ast`, `--cuadruplos` y `--asm`.
- Se creó `GRAMATICA.md`, `README.md`, el diagrama del registro de activación y casos de éxito/error.
- Se generaron los `.asm` de los casos válidos y de los tres errores de ejecución.
- `run_tests.py` ejecuta 12 pruebas automatizadas; en el entorno de construcción las 12 pasaron.

## Pendiente externo

No se pudo ejecutar MARS 4.5 en el entorno de construcción porque el JAR no estaba disponible y la descarga externa no pudo completarse. Por eso tampoco se fabricaron capturas. Antes de entregar, el estudiante debe abrir los tres `.asm` pedidos en MARS 4.5, ejecutar y guardar capturas reales en `tests/capturas/`.
