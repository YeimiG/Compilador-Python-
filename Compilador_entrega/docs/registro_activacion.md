# Registro de activación

La implementación usa una pila de ejecución. El llamador coloca argumentos de 8 bytes en la pila. La función reserva un marco de 8 bytes para los registros de retorno y el marco anterior, y reserva debajo el espacio de variables locales y temporales.

```text
                 direcciones mayores
        +-----------------------------+
        | argumento 1                 | 8 + 8*(n-1)($fp)
        | ...                         |
        | argumento n                 | 8($fp)
        +-----------------------------+
        | $fp anterior                | 0($fp)
        | $ra guardado                | 4($fp)
        +-----------------------------+ <- $fp
        | local/temporal 1            | -8($fp)
        | local/temporal 2            | -16($fp)
        | ...                         |
        +-----------------------------+ <- $sp
                 direcciones menores
```

El prólogo guarda `$ra` y `$fp`, establece el nuevo `$fp`, reserva locales e incrementa el contador global de profundidad. El epílogo decrementa el contador, restaura `$sp`, `$fp` y `$ra`, y ejecuta `jr $ra`. Esto permite llamadas anidadas y recursivas. Si la profundidad supera 1000 se deriva a `__err_stack`.
