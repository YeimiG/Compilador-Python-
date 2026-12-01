# Compilador educativo a MIPS32

Proyecto de Compiladores implementado en **Python puro**. No utiliza PLY, ANTLR, Flex, Bison ni bibliotecas externas de análisis. La sintaxis es imperativa tipo C, de acuerdo con las plantillas entregadas: tipos explícitos, bloques `{}`, paréntesis y sentencias terminadas en `;`.

## 1. Requisitos

- Python 3.8 o superior.
- Java para ejecutar MARS 4.5.
- MARS 4.5 (`Mars4_5.jar`) descargado por separado desde https://github.com/dpetersanderson/MARS/releases.

No hay dependencias que instalar con pip.

## 2. Archivos principales

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Coordina las fases y las opciones de consola. |
| `lexer.py` | Convierte caracteres en tokens y registra errores léxicos con línea/columna. |
| `sintactico.py` | Parser descendente recursivo, AST y recuperación en modo pánico. |
| `semantico.py` | Tabla de símbolos, ámbitos, tipos y verificaciones semánticas. |
| `intermedio.py` | Traduce AST decorado a cuádruplos/código de tres direcciones. |
| `mips.py` | Traduce cuádruplos a MIPS32 compatible con MARS. |
| `GRAMATICA.md` | Gramática EBNF y precedencia de operadores. |

## 3. Uso

Desde la carpeta raíz:

```bash
python main.py tests/caso_valido.txt --tokens
python main.py tests/caso_valido.txt --ast
python main.py tests/caso_valido.txt --cuadruplos
python main.py tests/caso_valido.txt --asm
```

Sin una opción explícita se genera ensamblador, por lo que también funciona:

```bash
python main.py tests/caso_valido.txt
```

`--asm` escribe el archivo `.asm` junto al archivo fuente. Por ejemplo, `tests/caso_valido.txt` produce `tests/caso_valido.asm`.

## 4. Ejecutar en MARS 4.5

Coloque `Mars4_5.jar` en la carpeta raíz (o adapte la ruta) y ejecute:

```bash
java -jar Mars4_5.jar nc tests/caso_valido.asm
```

También puede abrir MARS gráficamente, seleccionar **File > Open**, abrir el `.asm`, pulsar **Assemble** y luego **Run**.

El ensamblador generado usa servicios de MARS para imprimir enteros, doubles y cadenas. Las pruebas de ejecución en MARS deben hacerse en el entorno donde esté instalado el simulador. Este paquete incluye los `.asm` generados, pero no incluye capturas de MARS porque no se debe presentar una captura simulada como evidencia de ejecución real.

## 5. Código intermedio

Cada cuádruplo tiene la forma `(op, arg1, arg2, result)`. Ejemplos:

```text
t1 = a + b
if_false t1 goto L1
goto L2
L1:
param t1
t2 = call calcular, 1
return t2
```

- `=` copia un operando a una variable/temporal.
- `+ - * /` y comparadores calculan el resultado en un temporal.
- `neg` y `not` implementan operadores unarios.
- `itof` convierte un entero a double.
- `label`, `goto`, `if_false` controlan el flujo.
- `param` prepara un argumento y `call` invoca una función.
- `func`, `end_func`, `return` delimitan funciones y retornos.
- `halt` finaliza el programa.

El generador evalúa los argumentos antes de emitir `param`, preservando el orden de evaluación. La conversión implícita permitida es `int` a `float`; no se permite `float` a `int`.

## 6. Fases del compilador

1. **Léxico:** reconoce palabras reservadas (`int`, `float`, `string`, `void`, `if`, `else`, `while`, `for`, `return`, `break`, `continue`), identificadores, literales, operadores y delimitadores. Los caracteres inválidos se reportan y el scanner continúa.
2. **Sintáctico:** parser descendente recursivo con precedencia de operadores. Construye el AST y recupera errores descartando tokens hasta un punto de sincronización (`;`, `}`, inicio de sentencia o EOF).
3. **Semántico:** registra funciones antes de recorrer cuerpos (permite recursión), administra ámbitos anidados y decora cada expresión con `.type`. Implementa las seis familias de verificaciones derivadas del `Verificador.py`: sombreado, uso fuera de ámbito, redeclaración, asignación incompatible, supresión de cascadas y acumulación de varios errores. Además valida llamadas, argumentos, condiciones y `return`.
4. **Código intermedio:** genera cuádruplos para expresiones, asignaciones, `if`, `while`, `for`, llamadas y retornos.
5. **MIPS:** genera MIPS32 con variables globales en `.data`, locales/temporales en registros de activación, convención de llamada, recursión y mensajes de error de ejecución.

## 7. Registro de activación

Cada llamada reserva 8 bytes para guardar `$fp` y `$ra`, y espacio local adicional de 8 bytes por variable/temporal. Los argumentos son apilados por el llamador antes de `jal`.

```text
Direcciones crecientes (relativas a $fp)

  +8 + 8*(n-1)  argumento 1 (si hay n argumentos)
  ...
  +16           argumento n-1
  +8            argumento n
   0             $fp anterior
  +4             $ra guardado (offset respecto a $sp antes de mover $fp;
                 el marco reserva 8 bytes: $fp en 0 y $ra en 4)
  -8             local/temporal 1
  -16            local/temporal 2
  ...

Direcciones decrecientes: espacio reservado para variables locales y temporales.
```

La implementación guarda `$fp` en `0($sp)` y `$ra` en `4($sp)` durante el prólogo. Los parámetros quedan por encima del marco; el primer parámetro se ubica en `8 + 8*(n-1)` respecto de `$fp` y el último en `8($fp)`. El epílogo restaura `$sp`, `$fp` y `$ra`.

## 8. Pruebas incluidas

- `tests/caso_valido.txt`: promedio de tres notas, función, `if`, `while`, `for` y llamada.
- `tests/caso_recursion.txt`: factorial recursivo.
- `tests/caso_error_division.txt`: división entre cero.
- `tests/caso_error_recursion.txt`: recursión sin condición de salida; debe activar el límite de 1000 llamadas.
- `tests/caso_error_sin_return.txt`: función no void que termina sin retornar.
- `tests/caso_error_lexico.txt`: carácter inválido.
- `tests/caso_error_sintactico.txt`: varios errores sintácticos en una corrida.
- `tests/caso_error_semantico.txt` y `tests/caso_seis_verificaciones.txt`: errores semánticos y los seis escenarios.

Generar ensamblador para los casos de ejecución:

```bash
python main.py tests/caso_valido.txt --asm
python main.py tests/caso_recursion.txt --asm
python main.py tests/caso_error_division.txt --asm
python main.py tests/caso_error_recursion.txt --asm
python main.py tests/caso_error_sin_return.txt --asm
```

Ejecutar los `.asm` en MARS 4.5 y guardar capturas reales en `tests/capturas/`.

## 9. Alcance y limitaciones conocidas

- El lenguaje es un subconjunto educativo de sintaxis tipo C, no Python real.
- El generador MIPS prioriza los tipos `int`, `float` y `string` en las operaciones implementadas. Las operaciones aritméticas `float` se generan como double; las comparaciones numéricas también se traducen.
- No se implementan arreglos, estructuras, punteros, operadores lógicos `&&`/`||`, ni bibliotecas estándar adicionales.
- El parser acumula errores sintácticos mediante modo pánico, pero tras un error estructural grave el AST recuperado puede no ser compilable; en ese caso las fases posteriores no se ejecutan.
- Antes de la defensa, ejecutar cada caso en la versión concreta de MARS 4.5 del laboratorio y guardar las capturas solicitadas.
