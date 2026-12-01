# Gramática del lenguaje (EBNF)

La sintaxis de las plantillas corresponde a un lenguaje imperativo con sintaxis tipo C. Los bloques se delimitan con `{}` y las sentencias terminan en `;`.

```ebnf
programa       = { externo } ;
externo        = funcion | declaracion ;
funcion        = tipo, identificador, "(", [ parametros ], ")", bloque ;
parametros     = parametro, { ",", parametro } ;
parametro      = tipo, identificador ;
declaracion    = tipo, variable, { ",", variable }, ";" ;
variable       = identificador, [ "=", expresion ] ;
tipo           = "int" | "float" | "string" | "void" ;
bloque         = "{", { sentencia }, "}" ;
sentencia      = bloque | declaracion | if | while | for | return | expresion, ";" | ";" ;
if             = "if", "(", expresion, ")", sentencia, [ "else", sentencia ] ;
while          = "while", "(", expresion, ")", sentencia ;
for            = "for", "(", [ declaracion_sin_punto_y_coma | expresion ], ";",
                 [ expresion ], ";", [ expresion ], ")", sentencia ;
return         = "return", [ expresion ], ";" ;
expresion      = asignacion ;
asignacion     = igualdad, [ "=", asignacion ] ;
igualdad       = relacional, { ("==" | "!="), relacional } ;
relacional     = aditiva, { ("<" | ">" | "<=" | ">="), aditiva } ;
aditiva        = multiplicativa, { ("+" | "-"), multiplicativa } ;
multiplicativa = unaria, { ("*" | "/"), unaria } ;
unaria         = ("-" | "!"), unaria | primaria ;
primaria       = entero | flotante | cadena | identificador,
                 [ "(", [ argumentos ], ")" ] | "(", expresion, ")" ;
argumentos     = expresion, { ",", expresion } ;
```

Precedencia, de menor a mayor: asignación, igualdad, relacionales, suma/resta, multiplicación/división, unarios y primarios. La asignación es asociativa a la derecha; los operadores binarios restantes son asociativos a la izquierda.

Comentarios: `//` hasta fin de línea y `/* ... */` multilínea.
